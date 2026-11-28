#!/usr/bin/env python
"""
Full Analysis Pipeline — Runs all 9 questions end-to-end.

Usage:
    python scripts/run_full_pipeline.py --config config.yaml
    python scripts/run_full_pipeline.py --config config.yaml --questions 1,2,3
    python scripts/run_full_pipeline.py --config config.yaml --resume-from checkpoint_3
"""
from __future__ import annotations

# Add src to path FIRST, before any other imports
import sys
from pathlib import Path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

# Verify path was added
assert src_path in sys.path, f"src_path not in sys.path: {sys.path[:3]}"

import argparse
import yaml
import pandas as pd
import numpy as np
import logging
from datetime import datetime
import pickle
import json

from src.compute.volume_price import volume_price_cross_correlation
from src.parse.batch_parser import parse_all_companies, load_snapshots_from_parquet, save_snapshots_to_parquet
from src.parse.earnings_parser import find_earnings_announcement_dates
from src.clean.defect_logger import get_logger, close_logger
from src.clean.handle_splits import detect_splits, adjust_prices_for_splits
from src.clean.handle_delisted import track_delisted_companies, get_survivorship_bias_note
from src.clean.handle_sector_change import track_sector_changes, get_sector_change_summary
from src.compute import (
    compute_daily_returns, compute_sector_returns, compute_cumulative_returns,
    compute_ranking_changes, compute_market_return,
    compute_sector_dispersion, compute_cumulative_spread, sectors_accounting_for_gap,
    compute_sector_correlation, compute_rolling_sector_correlation, correlation_on_extreme_days,
    detect_volume_spikes, analyze_volume_price_lead_lag, volume_spike_return_analysis,
    compute_earnings_reaction, compute_estimate_errors, sector_estimate_error_summary,
    analyze_estimate_revisions, earnings_reaction_by_beat_miss,
    prepare_financial_panel, analyze_margin_vs_return, analyze_debt_vs_volatility,
    analyze_pbr_under1, pbr_under1_deep_dive,
    generate_all_definition_notes, definition_note_template,
    ReturnConfig, EarningsConfig, FinancialConfig,
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Pipeline:
    """Main pipeline orchestrator with checkpointing."""

    def __init__(self, config_path: str):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.data_root = Path(self.config['data']['server_root'])
        self.output_dir = Path(self.config['output']['processed_dir'])
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.checkpoint_dir = self.output_dir / "checkpoints"
        self.checkpoint_dir.mkdir(exist_ok=True)

        self.results_dir = self.output_dir / "results"
        self.results_dir.mkdir(exist_ok=True)

        self.defect_dir = self.output_dir / "defects"
        self.defect_dir.mkdir(exist_ok=True)

        # Config values
        self.start_date = self.config['data']['start_date']
        self.end_date = self.config['data']['end_date']
        self.split_threshold = self.config['definitions']['split_threshold']
        self.volume_spike_zscore = self.config['definitions']['volume_spike_zscore']
        self.return_type = self.config['definitions']['return_type']
        self.weighting = self.config['definitions']['weighting']
        self.min_companies_per_sector = self.config['data']['min_companies_per_sector']

        self.return_config = ReturnConfig(
            return_type=self.return_type,
            weighting=self.weighting,
            split_threshold=self.split_threshold
        )
        self.earnings_config = EarningsConfig()
        self.financial_config = FinancialConfig()

        # State
        self.snapshots = None
        self.daily_returns = None
        self.sector_returns = None
        self.sector_cumulative = None
        self.market_return = None
        self.earnings_dates = None
        self.earnings_records = None
        self.delisted_info = None
        self.sector_changes_log = None

    def save_checkpoint(self, name: str, data: Any):
        """Save a checkpoint."""
        path = self.checkpoint_dir / f"{name}.pkl"
        with open(path, 'wb') as f:
            pickle.dump(data, f)
        logger.info(f"Checkpoint saved: {name}")

    def load_checkpoint(self, name: str) -> Any:
        """Load a checkpoint."""
        path = self.checkpoint_dir / f"{name}.pkl"
        if path.exists():
            with open(path, 'rb') as f:
                data = pickle.load(f)
            logger.info(f"Checkpoint loaded: {name}")
            return data
        return None

    def checkpoint_exists(self, name: str) -> bool:
        return (self.checkpoint_dir / f"{name}.pkl").exists()

    # ==================== STAGE 1: DATA LOADING & PARSING ====================

    def stage1_parse(self, force: bool = False) -> pd.DataFrame:
        """Parse all HTML files into snapshots."""
        if not force and self.checkpoint_exists("snapshots"):
            self.snapshots = self.load_checkpoint("snapshots")
            return self.snapshots

        logger.info("=" * 60)
        logger.info("STAGE 1: Parsing HTML files from server")
        logger.info("=" * 60)

        # Use the parse_all_companies function
        snapshots = parse_all_companies(
            server_root=str(self.data_root),
            start_date=self.start_date,
            end_date=self.end_date,
            config=self.config
        )

        self.snapshots = snapshots
        self.save_checkpoint("snapshots", snapshots)

        # Also save as parquet for faster reload
        save_snapshots_to_parquet(snapshots, self.output_dir / "snapshots.parquet")

        logger.info(f"Parsed {len(snapshots)} snapshots for {snapshots['stock_code'].nunique()} companies")
        return snapshots

    # ==================== STAGE 2: CLEANING ====================

    def stage2_clean(self, force: bool = False) -> pd.DataFrame:
        """Clean data: splits, delisted, sector changes."""
        if not force and self.checkpoint_exists("cleaned_snapshots"):
            self.snapshots = self.load_checkpoint("cleaned_snapshots")
            self.delisted_info = self.load_checkpoint("delisted_info")
            self.sector_changes_log = self.load_checkpoint("sector_changes_log")
            return self.snapshots

        logger.info("=" * 60)
        logger.info("STAGE 2: Cleaning (splits, delisted, sector changes)")
        logger.info("=" * 60)

        # 2a: Handle stock splits
        logger.info("Detecting and adjusting for stock splits...")
        splits = detect_splits(self.snapshots)
        split_adjusted = adjust_prices_for_splits(self.snapshots, splits)
        self.snapshots['close_price'] = split_adjusted['close_price_adj']
        # Volume is not returned as *_adj by adjust_prices_for_splits; adjust if 'volume' exists
        if 'volume' in self.snapshots.columns and not splits.empty:
            vol_adj = self.snapshots['volume'].astype(float).copy()
            for _, sp in splits.iterrows():
                m = (self.snapshots['stock_code'] == sp['stock_code']) & (self.snapshots['date'] < sp['date'])
                r = float(sp.get('split_ratio', 1.0) or 1.0)
                if r != 0:
                    vol_adj.loc[m] = vol_adj.loc[m] * r
            self.snapshots['volume'] = vol_adj

        # 2b: Track delisted companies
        logger.info("Tracking delisted companies...")
        self.snapshots, self.delisted_info = track_delisted_companies(
            self.snapshots,
            gap_threshold_days=self.config.get('cleaning', {}).get('delist_gap_days', 30)
        )

        # 2c: Track sector changes
        logger.info("Tracking sector changes...")
        self.snapshots, self.sector_changes_log = track_sector_changes(
            self.snapshots,
            method=self.config.get('cleaning', {}).get('sector_method', 'sector_on_date')
        )

        self.save_checkpoint("cleaned_snapshots", self.snapshots)
        self.save_checkpoint("delisted_info", self.delisted_info)
        self.save_checkpoint("sector_changes_log", self.sector_changes_log)

        # Save survivorship bias note
        total_companies = self.snapshots['stock_code'].nunique()
        bias_note = get_survivorship_bias_note(self.delisted_info, total_companies)
        (self.defect_dir / "survivorship_bias_note.txt").write_text(bias_note, encoding='utf-8')
        logger.info(bias_note)

        return self.snapshots

    # ==================== STAGE 3: RETURNS COMPUTATION ====================

    def stage3_returns(self, force: bool = False) -> pd.DataFrame:
        """Compute daily, sector, and cumulative returns."""
        if not force and self.checkpoint_exists("daily_returns"):
            self.daily_returns = self.load_checkpoint("daily_returns")
            self.sector_returns = self.load_checkpoint("sector_returns")
            self.sector_cumulative = self.load_checkpoint("sector_cumulative")
            self.market_return = self.load_checkpoint("market_return")
            return self.daily_returns

        logger.info("=" * 60)
        logger.info("STAGE 3: Computing returns")
        logger.info("=" * 60)

        # Daily returns
        logger.info("Computing daily returns...")
        self.daily_returns = compute_daily_returns(self.snapshots, self.return_config)
        self.save_checkpoint("daily_returns", self.daily_returns)

        # Sector returns
        logger.info("Computing sector returns...")
        self.sector_returns = compute_sector_returns(self.daily_returns, self.return_config)
        self.save_checkpoint("sector_returns", self.sector_returns)

        # Cumulative sector returns
        logger.info("Computing cumulative returns...")
        self.sector_cumulative = compute_cumulative_returns(self.sector_returns)
        self.save_checkpoint("sector_cumulative", self.sector_cumulative)

        # Market return
        logger.info("Computing market return...")
        self.market_return = compute_market_return(self.daily_returns, self.return_config)
        self.save_checkpoint("market_return", self.market_return)

        logger.info(f"Daily returns: {len(self.daily_returns)} rows, {self.daily_returns['stock_code'].nunique()} companies")
        logger.info(f"Sector returns: {len(self.sector_returns)} rows, {self.sector_returns['sector'].nunique()} sectors")
        return self.daily_returns

    # ==================== STAGE 4: EARNINGS DATES ====================

    def stage4_earnings(self, force: bool = False) -> pd.DataFrame:
        """Extract earnings announcement dates from earnings table hashes."""
        if not force and self.checkpoint_exists("earnings_dates"):
            self.earnings_dates = self.load_checkpoint("earnings_dates")
            self.earnings_records = self.load_checkpoint("earnings_records")
            return self.earnings_dates

        logger.info("=" * 60)
        logger.info("STAGE 4: Extracting earnings announcement dates")
        logger.info("=" * 60)

        # Get unique company/date combinations from snapshots
        company_dates = self.snapshots[['date', 'stock_code']].drop_duplicates()
        company_dates['date'] = pd.to_datetime(company_dates['date'])

        # Find earnings dates via hash changes
        logger.info("Detecting earnings announcement dates via table hash changes...")
        self.earnings_dates = find_earnings_announcement_dates(
            server_root=str(self.data_root),
            company_dates=company_dates,
            lookback_days=5
        )

        # Also parse full earnings records for estimate analysis
        logger.info("Parsing earnings records for estimate analysis...")
        from parse.earnings_parser import parse_all_earnings_tables
        self.earnings_records = parse_all_earnings_tables(
            server_root=str(self.data_root),
            company_dates=company_dates
        )

        self.save_checkpoint("earnings_dates", self.earnings_dates)
        self.save_checkpoint("earnings_records", self.earnings_records)

        logger.info(f"Found {len(self.earnings_dates)} earnings announcements")
        logger.info(f"Parsed {len(self.earnings_records)} earnings records")
        return self.earnings_dates

    # ==================== QUESTIONS 1-9 ====================

    def run_question1(self) -> dict:
        """Q1: Market cap ranking changes."""
        logger.info("Running Question 1: Market cap ranking changes...")

        start_top, end_top, summary = compute_ranking_changes(
            self.snapshots,
            start_date=self.start_date,
            end_date=self.end_date,
            top_n=30
        )

        # Save results
        start_top.to_csv(self.results_dir / "q1_start_top30.csv", index=False)
        end_top.to_csv(self.results_dir / "q1_end_top30.csv", index=False)
        with open(self.results_dir / "q1_summary.json", 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"Q1: {summary['n_stayed_in_top']} stayed, {summary['n_newcomers']} newcomers, {summary['n_dropouts']} dropouts")
        return {'start_top': start_top, 'end_top': end_top, 'summary': summary}

    def run_question2(self) -> dict:
        """Q2: Sector return gap and dispersion."""
        logger.info("Running Question 2: Sector return gap...")

        # Dispersion over time
        if getattr(self, 'sector_returns', None) is None:
            self.stage3_returns(force=False)
        if getattr(self, 'sector_returns', None) is None:
            self.sector_returns = compute_sector_returns(self.daily_returns, self.return_config)
        dispersion = compute_sector_dispersion(self.sector_returns, frequency='monthly')
        dispersion.to_csv(self.results_dir / "q2_dispersion_monthly.csv", index=False)

        # Cumulative spread
        if getattr(self, 'sector_cumulative', None) is None:
            sc = self.sector_returns.sort_values(['sector', 'date']).copy()
            sc['cumulative_return'] = sc.groupby('sector')['sector_return'].transform(lambda s: (1 + s.fillna(0)).cumprod() - 1)
            self.sector_cumulative = sc
        spread = compute_cumulative_spread(self.sector_cumulative)
        spread.to_csv(self.results_dir / "q2_cumulative_spread.csv", index=False)

        # Sectors accounting for gap
        gap_sectors = sectors_accounting_for_gap(self.sector_cumulative)
        gap_sectors.to_csv(self.results_dir / "q2_gap_sectors.csv", index=False)

        logger.info(f"Q2: Avg monthly dispersion: {dispersion['dispersion'].mean():.4f}")
        return {'dispersion': dispersion, 'spread': spread, 'gap_sectors': gap_sectors}

    def run_question3(self) -> dict:
        """Q3: Sector correlation changes."""
        logger.info("Running Question 3: Sector correlation...")

        # Full period correlation
        corr_matrix = compute_sector_correlation(
            self.daily_returns,
            min_companies_per_sector=self.min_companies_per_sector
        )
        corr_matrix.to_csv(self.results_dir / "q3_correlation_matrix.csv")

        # Rolling correlation
        rolling_corr = compute_rolling_sector_correlation(
            self.daily_returns,
            window_days=60,
            min_companies_per_sector=self.min_companies_per_sector
        )
        rolling_corr.to_csv(self.results_dir / "q3_rolling_correlation.csv", index=False)

        # Extreme vs ordinary days
        extreme_corr = correlation_on_extreme_days(
            self.daily_returns,
            self.market_return,
            extreme_threshold=0.02,
            min_companies_per_sector=self.min_companies_per_sector
        )
        extreme_corr.to_csv(self.results_dir / "q3_extreme_vs_ordinary.csv", index=False)

        logger.info(f"Q3: Extreme day avg corr: {extreme_corr[extreme_corr['day_type']=='extreme']['avg_correlation'].values[0] if not extreme_corr.empty else 'N/A'}")
        return {
            'corr_matrix': corr_matrix,
            'rolling_corr': rolling_corr,
            'extreme_corr': extreme_corr
        }

    

    def run_question4(self) -> dict:
        """Q4: Volume-price lead-lag."""
        logger.info("Running Question 4: Volume-price lead-lag...")

        # Lead-lag analysis
        lead_lag = analyze_volume_price_lead_lag(
        self.snapshots,
        max_lag=5,
        zscore_threshold=self.volume_spike_zscore
        )
        lead_lag.to_csv(self.results_dir / "q4_lead_lag.csv", index=False)

        # Post-spike returns
        spike_returns = volume_spike_return_analysis(
        self.snapshots,
        zscore_threshold=self.volume_spike_zscore,
        forward_days=5
        )
        spike_returns.to_csv(self.results_dir / "q4_spike_returns.csv", index=False)

        # Sector-level cross-correlation
        cross_corr = volume_price_cross_correlation(self.snapshots, max_lag=10)
        cross_corr.to_csv(self.results_dir / "q4_cross_correlation.csv", index=False)

        logger.info(f"Q4: {(lead_lag['p_value'] < 0.05).sum() if 'p_value' in lead_lag.columns else 0} companies with significant lead-lag")
        return {'lead_lag': lead_lag, 'spike_returns': spike_returns, 'cross_corr': cross_corr}

    def run_question5(self) -> dict:
        """Q5: Earnings reaction timing."""
        logger.info("Running Question 5: Earnings reaction...")

        reactions = compute_earnings_reaction(
            self.daily_returns,
            self.earnings_dates,
            self.earnings_config,
            market_return=self.market_return
        )
        reactions.to_csv(self.results_dir / "q5_earnings_reactions.csv", index=False)

        # By beat/miss if estimate errors available
        if self.earnings_records is not None and len(self.earnings_records) > 0:
            estimate_errors = compute_estimate_errors(self.earnings_records, self.earnings_config)
            if not estimate_errors.empty:
                beat_miss_reaction = earnings_reaction_by_beat_miss(reactions, estimate_errors)
                beat_miss_reaction.to_csv(self.results_dir / "q5_reaction_by_beat_miss.csv", index=False)

        logger.info(f"Q5: {len(reactions)} earnings reactions computed")
        return {'reactions': reactions}

    def run_question6(self) -> dict:
        """Q6: Estimate errors and revisions."""
        logger.info("Running Question 6: Estimate errors...")

        if self.earnings_records is None or len(self.earnings_records) == 0:
            logger.warning("No earnings records available for Q6")
            return {}

        estimate_errors = compute_estimate_errors(self.earnings_records, self.earnings_config)
        estimate_errors.to_csv(self.results_dir / "q6_estimate_errors.csv", index=False)

        # Sector summary
        sector_info = self.snapshots[['stock_code', 'sector']].drop_duplicates()
        sector_summary = sector_estimate_error_summary(estimate_errors, sector_info)
        sector_summary.to_csv(self.results_dir / "q6_sector_summary.csv", index=False)

        # Revisions analysis
        revisions = analyze_estimate_revisions(self.earnings_records, self.earnings_config)
        revisions.to_csv(self.results_dir / "q6_revisions.csv", index=False)

        logger.info(f"Q6: {len(estimate_errors)} estimate errors, {len(revisions)} revision analyses")
        return {'estimate_errors': estimate_errors, 'sector_summary': sector_summary, 'revisions': revisions}

    def run_question7(self) -> dict:
        """Q7: Operating margin vs forward returns."""
        logger.info("Running Question 7: Operating margin vs returns...")

        panel = prepare_financial_panel(self.snapshots, self.daily_returns, forward_days=252)
        margin_results = analyze_margin_vs_return(panel, self.financial_config)
        margin_results.to_csv(self.results_dir / "q7_margin_vs_return.csv", index=False)

        logger.info(f"Q7: {len(margin_results)} sector regressions")
        return {'panel': panel, 'margin_results': margin_results}

    def run_question8(self) -> dict:
        """Q8: Debt ratio vs volatility."""
        logger.info("Running Question 8: Debt ratio vs volatility...")

        # Reuse panel from Q7 or recompute
        panel = prepare_financial_panel(self.snapshots, self.daily_returns, forward_days=60)
        debt_results = analyze_debt_vs_volatility(panel, self.financial_config)
        debt_results.to_csv(self.results_dir / "q8_debt_vs_volatility.csv", index=False)

        logger.info(f"Q8: {len(debt_results)} sector regressions")
        return {'debt_results': debt_results}

    def run_question9(self) -> dict:
        """Q9: PBR < 1 outcomes."""
        logger.info("Running Question 9: PBR < 1 outcomes...")

        panel = prepare_financial_panel(self.snapshots, self.daily_returns, forward_days=252)
        pbr_results = analyze_pbr_under1(panel, self.financial_config)
        pbr_results.to_csv(self.results_dir / "q9_pbr_under1.csv", index=False)

        # Deep dive
        deep_dive = pbr_under1_deep_dive(panel, self.financial_config, top_n=50)
        deep_dive.to_csv(self.results_dir / "q9_pbr_deep_dive.csv", index=False)

        logger.info(f"Q9: {len(pbr_results)} PBR<1 analyses")
        return {'pbr_results': pbr_results, 'deep_dive': deep_dive}

    def run_all_questions(self, questions: Optional[List[int]] = None) -> dict:
        """Run selected questions."""
        if questions is None:
            questions = list(range(1, 10))

        results = {}
        question_funcs = {
            1: self.run_question1,
            2: self.run_question2,
            3: self.run_question3,
            4: self.run_question4,
            5: self.run_question5,
            6: self.run_question6,
            7: self.run_question7,
            8: self.run_question8,
            9: self.run_question9,
        }

        for q in questions:
            if q in question_funcs:
                logger.info(f"\n{'='*60}")
                logger.info(f"QUESTION {q}")
                logger.info(f"{'='*60}")
                try:
                    results[f'Q{q}'] = question_funcs[q]()
                except Exception as e:
                    logger.error(f"Question {q} failed: {e}")
                    results[f'Q{q}'] = {'error': str(e)}

        # Generate definition notes
        logger.info("\nGenerating Definition Notes...")
        notes = generate_all_definition_notes(results)
        for q, note in notes.items():
            (self.results_dir / f"definition_note_{q}.txt").write_text(note, encoding='utf-8')

        # Save combined results summary
        summary = {
            'period': f"{self.start_date} to {self.end_date}",
            'n_companies': self.snapshots['stock_code'].nunique() if self.snapshots is not None else 0,
            'n_sectors': self.sector_returns['sector'].nunique() if self.sector_returns is not None else 0,
            'questions_completed': [q for q in questions if f'Q{q}' in results and 'error' not in results.get(f'Q{q}', {})],
            'timestamp': datetime.now().isoformat()
        }
        with open(self.results_dir / "pipeline_summary.json", 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2, default=str)

        return results


def main():
    parser = argparse.ArgumentParser(description="Run full analysis pipeline")
    parser.add_argument('--config', default='config.yaml', help='Config file path')
    parser.add_argument('--questions', help='Comma-separated question numbers (e.g., 1,2,3)')
    parser.add_argument('--force', action='store_true', help='Force recompute (ignore checkpoints)')
    parser.add_argument('--resume-from', help='Resume from checkpoint name')
    parser.add_argument('--stage', help='Run only specific stage (parse, clean, returns, earnings, all)')

    args = parser.parse_args()

    pipeline = Pipeline(args.config)

    # Parse questions
    questions = None
    if args.questions:
        questions = [int(q.strip()) for q in args.questions.split(',')]

    # Run pipeline stages
    if args.stage in [None, 'parse', 'all']:
        pipeline.stage1_parse(force=args.force)

    if args.stage in [None, 'clean', 'all']:
        pipeline.stage2_clean(force=args.force)

    if args.stage in [None, 'returns', 'all']:
        pipeline.stage3_returns(force=args.force)

    if args.stage in [None, 'earnings', 'all']:
        pipeline.stage4_earnings(force=args.force)

    if args.stage in [None, 'all']:
        pipeline.run_all_questions(questions)

    # Close defect logger
    close_logger()

    logger.info("\n" + "=" * 60)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Results saved to: {pipeline.results_dir}")
    logger.info(f"Defects logged to: {pipeline.defect_dir}")


if __name__ == '__main__':
    main()
