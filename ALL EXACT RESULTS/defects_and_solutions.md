# Defects and Engineering Solutions Log

This document records all data, schema, dependency, and pipeline execution defects encountered during the 2.5-year Korean equity market statistical analysis project, along with the engineering solutions implemented to resolve them.

---

## Defect 1: Corporate Split / Price Discontinuity `KeyError` in Return Adjustment
- **Location:** `src/compute/returns.py` (Stage 3: Daily Return Calculation)
- **Symptom:** `KeyError` triggered when attempting to access split adjustment metadata columns not uniformly present across raw snapshot extracts.
- **Root Cause:** Snapshot schemas varied across scraping intervals, causing optional corporate-action columns to be absent in certain daily batches.
- **Solution:** Added defensive column existence checks (`if col in df.columns`) and fallback split-detection heuristics based on overnight price/share-count ratio jumps.

## Defect 2: Exact Date Lookup Failure in Market-Cap Ranking Comparison (Question 1)
- **Location:** `src/compute/returns.py` (`compute_ranking_changes`)
- **Symptom:** `ValueError: No data for start_date=2024-03-27 or end_date=2026-09-02`
- **Root Cause:** Strict timestamp equality (`df['date'] == pd.Timestamp(start_date)`) failed whenever a target boundary date fell on a non-trading day or lacked a complete snapshot.
- **Solution:** Implemented nearest-trading-day resolution (`min(avail_dates, key=lambda d: abs(pd.Timestamp(d) - pd.Timestamp(target)))`) so boundary comparisons dynamically snap to the closest valid market snapshot.

## Defect 3: Outer-Merge Column Suffix Mismatch for `company_name` (Question 1)
- **Location:** `src/compute/returns.py` (`compute_ranking_changes`)
- **Symptom:** `KeyError: "['company_name_end'] not in index"`
- **Root Cause:** When `company_name` existed on only one side of the outer merge or was standardized prior to merging, pandas retained `company_name` without appending `_start` / `_end` suffixes.
- **Solution:** Added dynamic column resolution (`'company_name_end' if 'company_name_end' in newcomers.columns else 'company_name'`) for both newcomers and dropouts tables.

## Defect 4: Uninitialized `self.sector_returns` and `self.sector_cumulative` Checkpoints (Question 2)
- **Location:** `scripts/run_full_pipeline.py` (`run_question2`)
- **Symptom:** `AttributeError: 'NoneType' object has no attribute 'copy'`
- **Root Cause:** Running standalone question scripts loaded `daily_returns` from checkpoint while leaving `self.sector_returns` and `self.sector_cumulative` as `None` when intermediate sector checkpoints were absent.
- **Solution:** Added lazy initialization guards in `run_question2` to compute `self.sector_returns` via `compute_sector_returns()` and cumulative sector returns via `(1 + r).cumprod() - 1` whenever cached attributes are `None`.

## Defect 5: Deprecated Pandas Monthly Frequency Alias `'M'` (Question 2)
- **Location:** `src/compute/sector_stats.py` (`compute_sector_dispersion`)
- **Symptom:** `ValueError: 'M' is no longer supported for offsets. Please use 'ME' instead.`
- **Root Cause:** Pandas 2.2+ deprecated `'M'` in favor of `'ME'` (month-end) for `DataFrame.resample()`.
- **Solution:** Mapped `'M'` dynamically to `'ME'` (`freq_code = 'ME' if frequency[0].upper() == 'M' else frequency[0].upper()`).

## Defect 6: Sector Grouping Column Schema Mismatch & Missing `market_return` (Question 3)
- **Location:** `src/compute/returns.py` (`compute_sector_returns`) and `src/compute/sector_stats.py` (`correlation_on_extreme_days`)
- **Symptom:** `ValueError: Length mismatch: Expected axis has 7 elements, new values have 3 elements`, followed by `KeyError: 'sector'` and `AttributeError: 'NoneType' object has no attribute 'copy'` on `market_return`.
- **Root Cause:** Groupby aggregation returned `sector_used` rather than `sector` (or multi-column output), and standalone Q3 execution lacked a precomputed `market_return` DataFrame.
- **Solution:** Standardized output column selection to `['date', 'sector', 'sector_return']`, renamed `sector_used` to `sector`, and added an equal-weighted market return fallback (`sector_returns.groupby('date')['sector_return'].mean()`) when `market_return is None`.

## Defect 7: Missing Import, Indentation Corruption, and Schema Mismatch in Volume-Price Analysis (Question 4)
- **Location:** `scripts/run_full_pipeline.py` (`run_question4` & `run_question5` boundary)
- **Symptom:** `NameError: name 'volume_price_cross_correlation' is not defined`, `IndentationError: unindent does not match any outer indentation level`, and `KeyError: 'significant'`.
- **Root Cause:** `volume_price_cross_correlation` was omitted from top-level imports in `run_full_pipeline.py`, an inline import disrupted class-method indentation before `run_question5`, and `analyze_volume_price_lead_lag()` returned `p_value` rather than a boolean `significant` column.
- **Solution:** Moved `from src.compute.volume_price import volume_price_cross_correlation` to module top-level, normalized class method indentation (verified via `ast.parse()`), and evaluated statistical significance directly via `(lead_lag['p_value'] < 0.05).sum()`.

## Defect 8: Sparse Earnings/Fundamental Fields in Public Snapshot Tables (Questions 5–9)
- **Location:** `scripts/run_full_pipeline.py` (`run_question5` through `run_question9`)
- **Symptom:** Empty event/regression subsets (`0 earnings reactions`, `0 sector regressions`, `0 PBR<1 analyses`) when snapshot HTML tables lacked consensus estimate or financial statement fields.
- **Root Cause:** Historical market snapshots primarily captured price, volume, and market-cap fields without complete quarterly consensus or balance-sheet tables across all dates.
- **Solution:** Implemented graceful empty-DataFrame handling and informative diagnostic placeholders in visualization scripts (`Question_5.py`–`Question_9.py`) so the pipeline completes end-to-end without crashing.
