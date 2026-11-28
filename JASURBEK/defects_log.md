# Data Quality & Defects Log (`JASURBEK/defects_log.md`)

- **Source file:** `JASURBEK/backup_snapshots.parquet`
- **Total parsed snapshot rows:** `2,403,074`
- **Unique raw `stock_code`:** `4,836` | **Cleaned 6-digit `stock_code`:** `4,836`
- **Unique raw `sector`:** `977` | **Cleaned `sector` (excl. `Invalid_Sector`):** `89`

## Key Defects Logged (3 Primary Issues + Supporting Checks)

1. **Defect 1 — Empty Financial Statement Columns (`0` Non-Null Rows):**
   - Affected columns: `revenue, operating_profit, operating_margin, roe, debt_ratio, eps, bps, dividend_per_share`
   - Observation: `0 / 2,403,074` non-null values in parsed snapshots.
   - Resolution: Kept in schema without dropping valid price/volume rows; excluded from Q2–Q4 return/volume calculations.

2. **Defect 2 — Extreme Single-Day Return Jumps (`|r| > 1000%`):**
   - Affected return observations: `30` rows (`|daily_return| > 10.0`, likely split/scale/data anomalies).
   - Resolution: Clipped daily returns to `[-0.95, 10.0]` (`ret_clean`) before computing sector dispersion, correlation, and post-spike forward returns.

3. **Defect 3 — Dirty & Corrupted `sector` Strings (`Jaemujeongbo` / `Bungi Gijun` & Malformed Labels):**
   - Report suffix occurrences (`Jaemujeongbo` / `Bungi Gijun`): `1,579,129` rows (`65.71%`).
   - Malformed / noisy sector labels (e.g., strings containing `-->`, `%`, `Pokdeung`, `Doyota`, or length `> 40` chars): `823,866` rows (`34.2838%`).
   - Resolution: Stripped report suffixes and isolated corrupted labels under `Invalid_Sector` so valid sector rankings and top-gap sector reporting remain clean.

### Supporting Data Checks
- **Missing / non-positive `close_price`:** `294` rows (`0.0122%`).
- **Zero / missing `volume`:** `104,579` rows (`4.35%`).
- **Missing `market_cap_100mn`:** `1` rows (`0.0000%`), handled with equal-weight fallback when missing.
