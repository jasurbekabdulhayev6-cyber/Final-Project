"""
Earnings Analysis — Reaction timing, estimate errors, revisions (Questions 5, 6)
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional
from scipy import stats
from dataclasses import dataclass


@dataclass
class EarningsConfig:
    """Configuration for earnings analysis."""
    reaction_window: int = 10  # Days to analyze after earnings
    estimate_lookback_days: int = 90  # Days before earnings to get consensus
    beat_threshold: float = 0.0  # EPS beat threshold
    in_line_tolerance: float = 0.02  # Within 2% = in-line


def compute_earnings_reaction(
    daily_returns: pd.DataFrame,
    earnings_dates: pd.DataFrame,
    config: Optional[EarningsConfig] = None,
    market_return: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Compute stock price reaction around earnings announcements (Question 5).

    Args:
        daily_returns: Company daily returns [date, stock_code, daily_return, sector_used]
        earnings_dates: Earnings announcement dates [date, stock_code, quarter, fiscal_year]
        config: EarningsConfig
        market_return: Market daily return for abnormal return calc [date, market_return]

    Returns:
        DataFrame with CAR (cumulative abnormal returns) per earnings event
    """
    if earnings_dates is None or (hasattr(earnings_dates, 'empty') and earnings_dates.empty):
        return pd.DataFrame()
    if config is None:
        config = EarningsConfig()

    results = []

    # Get unique companies with earnings
    for code in earnings_dates['stock_code'].unique():
        company_returns = daily_returns[daily_returns['stock_code'] == code].copy()
        company_returns['date'] = pd.to_datetime(company_returns['date'])
        company_returns = company_returns.sort_values('date').set_index('date')

        company_earnings = earnings_dates[earnings_dates['stock_code'] == code].copy()
        company_earnings['date'] = pd.to_datetime(company_earnings['date'])

        for _, earn in company_earnings.iterrows():
            earn_date = earn['date']

            # Find index of earnings date in returns
            if earn_date not in company_returns.index:
                # Find nearest trading day
                idx = company_returns.index.get_indexer([earn_date], method='nearest')[0]
                if idx == -1:
                    continue
                earn_date = company_returns.index[idx]

            # Get window around earnings
            loc = company_returns.index.get_loc(earn_date)
            start = max(0, loc - 1)  # Day before earnings
            end = min(len(company_returns), loc + config.reaction_window)

            window_returns = company_returns.iloc[start:end].copy()

            if len(window_returns) < 3:
                continue

            # Compute cumulative return
            cum_ret = (1 + window_returns['daily_return']).prod() - 1

            # Compute abnormal return if market return provided
            abnormal_ret = np.nan
            if market_return is not None:
                mkt = market_return.copy()
                mkt['date'] = pd.to_datetime(mkt['date'])
                mkt = mkt.set_index('date')
                mkt_window = mkt.loc[window_returns.index[0]:window_returns.index[-1], 'market_return']
                if len(mkt_window) == len(window_returns):
                    abn = (1 + window_returns['daily_return'] - mkt_window.values).prod() - 1
                    abnormal_ret = abn

            results.append({
                'stock_code': code,
                'sector': window_returns['sector_used'].iloc[0] if 'sector_used' in window_returns.columns else '',
                'earnings_date': earn['date'],
                'quarter': earn.get('quarter', ''),
                'fiscal_year': earn.get('fiscal_year', ''),
                'cum_return': cum_ret,
                'abnormal_return': abnormal_ret,
                'window_days': len(window_returns)
            })

    return pd.DataFrame(results)


def compute_estimate_errors(
    earnings_records: pd.DataFrame,
    config: Optional[EarningsConfig] = None
) -> pd.DataFrame:
    """
    Compute estimate vs actual errors (Question 6).

    Args:
        earnings_records: Parsed earnings data with [stock_code, date, metric, actual, estimate, estimate_date]
        config: EarningsConfig

    Returns:
        DataFrame with [stock_code, earnings_date, metric, actual, estimate, error, error_pct, beat_miss_inline]
    """
    if config is None:
        config = EarningsConfig()

    df = earnings_records.copy()

    # Focus on EPS estimates (can also do revenue, OP)
    eps_df = df[df['metric'].str.upper().isin(['EPS', 'EPS_DILUTED'])].copy()

    # For each earnings announcement, find the consensus estimate from ~90 days before
    results = []

    for code in eps_df['stock_code'].unique():
        company_eps = eps_df[eps_df['stock_code'] == code].sort_values('date')

        for _, row in company_eps.iterrows():
            earn_date = pd.Timestamp(row['date'])
            actual = row['actual']

            # Get estimates within lookback window
            estimates = company_eps[
                (company_eps['date'] < earn_date) &
                (company_eps['date'] >= earn_date - pd.Timedelta(days=config.estimate_lookback_days)) &
                (company_eps['estimate'].notna())
            ].copy()

            if estimates.empty:
                continue

            # Use median estimate as consensus (robust to outliers)
            consensus = estimates['estimate'].median()

            if consensus == 0:
                continue

            error = actual - consensus
            error_pct = error / abs(consensus)

            # Classify beat/miss/in-line
            if error_pct > config.in_line_tolerance:
                beat_miss = 'BEAT'
            elif error_pct < -config.in_line_tolerance:
                beat_miss = 'MISS'
            else:
                beat_miss = 'IN_LINE'

            results.append({
                'stock_code': code,
                'earnings_date': earn_date,
                'metric': row['metric'],
                'actual': actual,
                'consensus_estimate': consensus,
                'error': error,
                'error_pct': error_pct,
                'beat_miss_inline': beat_miss,
                'n_estimates': len(estimates),
                'estimate_std': estimates['estimate'].std()
            })

    return pd.DataFrame(results)


def sector_estimate_error_summary(
    estimate_errors: pd.DataFrame,
    sector_info: pd.DataFrame
) -> pd.DataFrame:
    """
    Summarize estimate errors by sector (Question 6).

    Args:
        estimate_errors: Output from compute_estimate_errors
        sector_info: DataFrame with [stock_code, sector]

    Returns:
        DataFrame with sector-level error stats
    """
    merged = estimate_errors.merge(sector_info, on='stock_code', how='left')

    summary = merged.groupby('sector').agg(
        n_events=('stock_code', 'count'),
        n_companies=('stock_code', 'nunique'),
        mean_error_pct=('error_pct', 'mean'),
        median_error_pct=('error_pct', 'median'),
        std_error_pct=('error_pct', 'std'),
        beat_rate=('beat_miss_inline', lambda x: (x == 'BEAT').mean()),
        miss_rate=('beat_miss_inline', lambda x: (x == 'MISS').mean()),
        inline_rate=('beat_miss_inline', lambda x: (x == 'IN_LINE').mean()),
        mean_abs_error=('error_pct', lambda x: x.abs().mean())
    ).reset_index()

    return summary.sort_values('mean_error_pct')


def analyze_estimate_revisions(
    earnings_records: pd.DataFrame,
    config: Optional[EarningsConfig] = None
) -> pd.DataFrame:
    """
    Analyze estimate revisions over time (Question 6 - how estimates changed before earnings).

    Args:
        earnings_records: Parsed earnings with estimate dates
        config: EarningsConfig

    Returns:
        DataFrame with revision analysis per earnings event
    """
    if config is None:
        config = EarningsConfig()

    df = earnings_records.copy()
    df['date'] = pd.to_datetime(df['date'])

    # Focus on EPS
    eps_df = df[df['metric'].str.upper().isin(['EPS', 'EPS_DILUTED'])].copy()

    results = []

    for code in eps_df['stock_code'].unique():
        company = eps_df[eps_df['stock_code'] == code].sort_values('date')

        for earn_date in company['date'].unique():
            earn_records = company[company['date'] == earn_date]
            actual_row = earn_records[earn_records['actual'].notna()]

            if actual_row.empty:
                continue

            actual = actual_row['actual'].values[0]

            # Get estimates before earnings
            pre_estimates = company[
                (company['date'] < earn_date) &
                (company['date'] >= earn_date - pd.Timedelta(days=config.estimate_lookback_days)) &
                (company['estimate'].notna())
            ].copy()

            if len(pre_estimates) < 2:
                continue

            # Sort by date
            pre_estimates = pre_estimates.sort_values('date')

            first_estimate = pre_estimates['estimate'].iloc[0]
            last_estimate = pre_estimates['estimate'].iloc[-1]
            median_estimate = pre_estimates['estimate'].median()

            # Revision direction
            revision = last_estimate - first_estimate
            revision_pct = revision / abs(first_estimate) if first_estimate != 0 else np.nan

            # Final error
            final_error = actual - median_estimate
            final_error_pct = final_error / abs(median_estimate) if median_estimate != 0 else np.nan

            # Did revisions improve or worsen accuracy?
            first_error = abs(actual - first_estimate) / abs(first_estimate) if first_estimate != 0 else np.nan
            last_error = abs(actual - last_estimate) / abs(last_estimate) if last_estimate != 0 else np.nan
            accuracy_improved = last_error < first_error

            results.append({
                'stock_code': code,
                'earnings_date': earn_date,
                'actual': actual,
                'first_estimate': first_estimate,
                'last_estimate': last_estimate,
                'median_estimate': median_estimate,
                'total_revision': revision,
                'revision_pct': revision_pct,
                'final_error_pct': final_error_pct,
                'accuracy_improved': accuracy_improved,
                'n_revisions': len(pre_estimates)
            })

    return pd.DataFrame(results)


def earnings_reaction_by_beat_miss(
    earnings_reactions: pd.DataFrame,
    estimate_errors: pd.DataFrame
) -> pd.DataFrame:
    """
    Analyze earnings reaction conditional on beat/miss (Question 5 + 6 combined).

    Args:
        earnings_reactions: Output from compute_earnings_reaction
        estimate_errors: Output from compute_estimate_errors

    Returns:
        DataFrame with reaction stats by beat/miss/in-line
    """
    merged = earnings_reactions.merge(
        estimate_errors[['stock_code', 'earnings_date', 'beat_miss_inline', 'error_pct']],
        on=['stock_code', 'earnings_date'],
        how='inner'
    )

    if merged.empty:
        return pd.DataFrame()

    summary = merged.groupby('beat_miss_inline').agg(
        n_events=('stock_code', 'count'),
        mean_cum_return=('cum_return', 'mean'),
        median_cum_return=('cum_return', 'median'),
        mean_abnormal_return=('abnormal_return', 'mean'),
        std_cum_return=('cum_return', 'std'),
        hit_rate_positive=('cum_return', lambda x: (x > 0).mean())
    ).reset_index()

    return summary