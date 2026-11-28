# Summary of Q2, Q3, and Q4 Results & Methodology (Updated & Cleaned)

## Methodology & Defect Handling
1. **Defect Handling (`JASURBEK/defects_log.md`):**
   - **Empty financial columns:** `0` non-null rows across 8 financial statement fields; excluded from Q2–Q4 calculations.
   - **Extreme single-day jumps:** `30` rows with `|r| > 1000%` clipped to `[-0.95, 10.0]` (`ret_clean`).
   - **Corrupted/dirty `sector` strings:** Stripped report suffixes (`1,579,129` rows) and isolated `823,866` malformed sector strings under `Invalid_Sector`.
2. **Sector Daily Returns:** Computed stock daily returns and aggregated by `(date, sector)` using positive market-cap weights (`market_cap_100mn > 0`) with equal-weight fallback.
3. **Q2 (Sector Dispersion & Gap):** Calculated daily cross-sectional standard deviation (`dispersion_std`), mean absolute deviation (`dispersion_mad`), and max-minus-min spread across cleaned sectors (`590` dates). Saved: `JASURBEK/q2_dispersion.png`.
4. **Q3 (Sector Correlation & Extreme Days):** Calculated pairwise Pearson correlations across cleaned sectors overall and during extreme market days (bottom 10% `<= -1.24%` or top 10% `>= 1.53%`) vs. normal days. Saved: `JASURBEK/q3_correlation.png`.
5. **Q4 (Volume Spikes & Forward Returns):** Defined volume spikes as 20-day rolling `vol_z >= 2.0` (`147,859` spike rows vs. `2,177,196` normal rows) and compared average `1D` and `5D` forward returns. Saved: `JASURBEK/q4_volume_spikes.png`.

## Key Results Table

| Question / Metric | Value | Notes |
|---|---|---|
| **Q2: Mean Daily Sector Dispersion (Std)** | `1.938%` | Across `590` trading dates |
| **Q2: Mean Daily Sector Dispersion (MAD)** | `1.281%` | Robust cross-sector spread |
| **Q2: Mean Daily Max-Min Sector Gap** | `13.049%` | Top gap sector (cleaned): `Jeongijangbi` |
| **Q3: Overall Mean Pairwise Correlation** | `0.3320` | Median: `0.3277` |
| **Q3: Extreme Days vs Normal Days Corr** | `0.5819` vs `0.1040` | Extreme days count: `118` |
| **Q4: Mean 1D Forward Return (Spike vs Normal)** | `0.122%` vs `0.086%` | Spike events (`z >= 2`): `147,859` |
| **Q4: Mean 5D Forward Return (Spike vs Normal)** | `0.574%` vs `0.436%` | Normal events (`z < 2`): `2,177,196` |
