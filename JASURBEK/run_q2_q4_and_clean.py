import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

src_path = Path("JASURBEK/backup_snapshots.parquet")
if not src_path.exists():
    src_path = Path("data/processed/snapshots.parquet")

out_dir = Path("JASURBEK")
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_parquet(src_path)
total_rows = len(df)

# 1. Clean stock_code
df["stock_code_clean"] = (
    df["stock_code"]
    .astype(str)
    .str.extract(r"(\d{6})")[0]
    .fillna(df["stock_code"].astype(str).str.strip())
)

# 2. Deep-clean sector labels & flag corrupted/noisy strings
raw_sector = df["sector"].astype(str)
dirty_report_mask = raw_sector.str.contains(
    r"Jaemujeongbo|Bungi\s*Gijun", case=False, regex=True, na=False
)
corrupted_sector_mask = (
    raw_sector.str.contains(r"-->|%|\bPokdeung\b|\bDoyota\b", case=False, regex=True, na=False)
    | (raw_sector.str.len() > 45)
)

sec = (
    raw_sector
    .str.replace(r"\s*Jaemujeongbo.*$", "", regex=True)
    .str.replace(r"\s*Bungi\s*Gijun.*$", "", regex=True)
    .str.replace(r"\s*-->.*$", "", regex=True)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

# Mark obviously corrupted sector strings as Invalid_Sector so they do not pollute sector rankings
bad_clean_mask = (
    sec.isin(["", "None", "nan", "NaN", "NULL"])
    | sec.str.contains(r"%|\bPokdeung\b|\bDoyota\b", case=False, regex=True, na=False)
    | (sec.str.len() > 40)
)
df["sector_clean"] = np.where(bad_clean_mask, "Invalid_Sector", sec)

# Count defects
zero_price = int((df["close_price"].isna() | (df["close_price"] <= 0)).sum())
zero_vol = int((df["volume"].isna() | (df["volume"] <= 0)).sum())
missing_mcap = int(df["market_cap_100mn"].isna().sum())
dirty_report_cnt = int(dirty_report_mask.sum())
corrupted_sec_cnt = int(bad_clean_mask.sum())

null_fin_cols = [
    c for c in [
        "revenue", "operating_profit", "operating_margin", "roe",
        "debt_ratio", "eps", "bps", "dividend_per_share"
    ] if c in df.columns and df[c].notna().sum() == 0
]

# Prepare cleaned dataframe for returns & Q2-Q4
df_clean = df.copy()
df_clean["sector_raw"] = df_clean["sector"]
df_clean["sector"] = df_clean["sector_clean"]
df_clean["stock_code_raw"] = df_clean["stock_code"]
df_clean["stock_code"] = df_clean["stock_code_clean"]
df_clean["date_dt"] = pd.to_datetime(df_clean["date"], errors="coerce")
df_clean = df_clean.dropna(subset=["date_dt", "close_price"]).sort_values(["stock_code", "date_dt"])
df_clean = df_clean[df_clean["close_price"] > 0].copy()

df_clean["ret"] = df_clean.groupby("stock_code")["close_price"].pct_change()
df_clean = df_clean.dropna(subset=["ret"])

extreme_jump_mask = df_clean["ret"].abs() > 10.0
extreme_jump_cnt = int(extreme_jump_mask.sum())
df_clean["ret_clean"] = df_clean["ret"].clip(-0.95, 10.0)

# Log all 3 major defect categories + supporting checks
defects_md = f"""# Data Quality & Defects Log (`JASURBEK/defects_log.md`)

- **Source file:** `{src_path}`
- **Total parsed snapshot rows:** `{total_rows:,}`
- **Unique raw `stock_code`:** `{df['stock_code'].nunique():,}` | **Cleaned 6-digit `stock_code`:** `{df['stock_code_clean'].nunique():,}`
- **Unique raw `sector`:** `{df['sector'].nunique():,}` | **Cleaned `sector` (excl. `Invalid_Sector`):** `{df.loc[df['sector_clean'] != 'Invalid_Sector', 'sector_clean'].nunique():,}`

## Key Defects Logged (3 Primary Issues + Supporting Checks)

1. **Defect 1 — Empty Financial Statement Columns (`0` Non-Null Rows):**
   - Affected columns: `{', '.join(null_fin_cols) if null_fin_cols else 'None'}`
   - Observation: `0 / {total_rows:,}` non-null values in parsed snapshots.
   - Resolution: Kept in schema without dropping valid price/volume rows; excluded from Q2–Q4 return/volume calculations.

2. **Defect 2 — Extreme Single-Day Return Jumps (`|r| > 1000%`):**
   - Affected return observations: `{extreme_jump_cnt:,}` rows (`|daily_return| > 10.0`, likely split/scale/data anomalies).
   - Resolution: Clipped daily returns to `[-0.95, 10.0]` (`ret_clean`) before computing sector dispersion, correlation, and post-spike forward returns.

3. **Defect 3 — Dirty & Corrupted `sector` Strings (`Jaemujeongbo` / `Bungi Gijun` & Malformed Labels):**
   - Report suffix occurrences (`Jaemujeongbo` / `Bungi Gijun`): `{dirty_report_cnt:,}` rows (`{dirty_report_cnt / max(total_rows, 1) * 100:.2f}%`).
   - Malformed / noisy sector labels (e.g., strings containing `-->`, `%`, `Pokdeung`, `Doyota`, or length `> 40` chars): `{corrupted_sec_cnt:,}` rows (`{corrupted_sec_cnt / max(total_rows, 1) * 100:.4f}%`).
   - Resolution: Stripped report suffixes and isolated corrupted labels under `Invalid_Sector` so valid sector rankings and top-gap sector reporting remain clean.

### Supporting Data Checks
- **Missing / non-positive `close_price`:** `{zero_price:,}` rows (`{zero_price / max(total_rows, 1) * 100:.4f}%`).
- **Zero / missing `volume`:** `{zero_vol:,}` rows (`{zero_vol / max(total_rows, 1) * 100:.2f}%`).
- **Missing `market_cap_100mn`:** `{missing_mcap:,}` rows (`{missing_mcap / max(total_rows, 1) * 100:.4f}%`), handled with equal-weight fallback when missing.
"""
(out_dir / "defects_log.md").write_text(defects_md, encoding="utf-8")

# Exclude Invalid_Sector from sector-level Q2/Q3 calculations
df_sec = df_clean[df_clean["sector"] != "Invalid_Sector"].copy()
df_sec["w"] = df_sec["market_cap_100mn"].where(df_sec["market_cap_100mn"] > 0, np.nan)

def calc_sector_daily(g):
    sec_w = g["w"]
    if sec_w.notna().sum() > 0 and sec_w.sum() > 0:
        w_norm = sec_w.fillna(sec_w.mean()).clip(lower=0)
        if w_norm.sum() > 0:
            s_ret = float(np.average(g["ret_clean"], weights=w_norm))
        else:
            s_ret = float(g["ret_clean"].mean())
    else:
        s_ret = float(g["ret_clean"].mean())
    return pd.Series({
        "sec_ret": s_ret,
        "n_stocks": g["stock_code"].nunique(),
        "total_vol": float(g["volume"].fillna(0).sum()),
    })

sec_daily = (
    df_sec.groupby(["date_dt", "sector"], as_index=False)
    .apply(calc_sector_daily, include_groups=False)
    .reset_index(drop=True)
)

# ==========================================
# Q2: Sector Dispersion & Spread / Gap
# ==========================================
disp_daily = (
    sec_daily.groupby("date_dt", as_index=False)
    .agg(
        dispersion_std=("sec_ret", "std"),
        dispersion_mad=("sec_ret", lambda x: float(np.mean(np.abs(x - np.mean(x))))),
        max_minus_min_gap=("sec_ret", lambda x: float(np.max(x) - np.min(x))),
        market_ret=("sec_ret", "mean"),
        n_sectors=("sector", "nunique"),
    )
    .sort_values("date_dt")
)

top_gap_sectors = (
    sec_daily.assign(abs_dev=lambda d: (d["sec_ret"] - d.groupby("date_dt")["sec_ret"].transform("mean")).abs())
    .groupby("sector", as_index=False)
    .agg(mean_abs_dev=("abs_dev", "mean"), mean_ret=("sec_ret", "mean"), std_ret=("sec_ret", "std"))
    .sort_values("mean_abs_dev", ascending=False)
)

plt.figure(figsize=(10, 5))
plt.plot(disp_daily["date_dt"], disp_daily["dispersion_std"] * 100, label="Cross-Sector Std Dev (%)")
plt.plot(disp_daily["date_dt"], disp_daily["dispersion_mad"] * 100, label="Cross-Sector MAD (%)", alpha=0.85)
plt.title("Q2: Daily Cross-Sector Return Dispersion (Cleaned Sectors)")
plt.xlabel("Date")
plt.ylabel("Dispersion (%)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out_dir / "q2_dispersion.png", dpi=150)
plt.close()

# ==========================================
# Q3: Sector Correlation & Extreme Days
# ==========================================
piv_ret = sec_daily.pivot(index="date_dt", columns="sector", values="sec_ret").sort_index()
corr_matrix = piv_ret.corr()

upper_vals = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)).stack()
avg_pairwise_corr = float(upper_vals.mean()) if len(upper_vals) else np.nan
median_pairwise_corr = float(upper_vals.median()) if len(upper_vals) else np.nan

mkt_series = piv_ret.mean(axis=1).dropna()
q10 = float(mkt_series.quantile(0.10)) if len(mkt_series) else np.nan
q90 = float(mkt_series.quantile(0.90)) if len(mkt_series) else np.nan
extreme_idx = mkt_series[(mkt_series <= q10) | (mkt_series >= q90)].index
normal_idx = mkt_series.index.difference(extreme_idx)

def mean_offdiag_corr(idx):
    sub = piv_ret.loc[piv_ret.index.intersection(idx)]
    if len(sub) < 3:
        return np.nan
    c = sub.corr()
    vals = c.where(np.triu(np.ones(c.shape), k=1).astype(bool)).stack()
    return float(vals.mean()) if len(vals) else np.nan

extreme_corr = mean_offdiag_corr(extreme_idx)
normal_corr = mean_offdiag_corr(normal_idx)

plt.figure(figsize=(8, 6))
top_secs = top_gap_sectors["sector"].head(12).tolist()
sub_corr = piv_ret[top_secs].corr() if len(top_secs) >= 2 else corr_matrix.iloc[:10, :10]
plt.imshow(sub_corr.values, aspect="auto", vmin=-1, vmax=1)
plt.colorbar(label="Pearson Correlation")
plt.xticks(range(len(sub_corr.columns)), sub_corr.columns, rotation=45, ha="right", fontsize=8)
plt.yticks(range(len(sub_corr.index)), sub_corr.index, fontsize=8)
plt.title("Q3: Sector Return Correlation Matrix (Top 12 Cleaned Sectors)")
plt.tight_layout()
plt.savefig(out_dir / "q3_correlation.png", dpi=150)
plt.close()

# ==========================================
# Q4: Volume Spikes & Post-Spike Returns
# ==========================================
df_q4 = df_clean.copy()
g_mean = df_q4.groupby("stock_code")["volume"].transform(lambda s: s.rolling(20, min_periods=5).mean())
g_std = df_q4.groupby("stock_code")["volume"].transform(lambda s: s.rolling(20, min_periods=5).std())
df_q4["vol_z"] = (df_q4["volume"] - g_mean) / g_std.replace(0, np.nan)
df_q4["fwd_1d_ret"] = df_q4.groupby("stock_code")["ret_clean"].shift(-1)
df_q4["fwd_5d_ret"] = (
    df_q4.groupby("stock_code")["close_price"].shift(-5) / df_q4["close_price"] - 1.0
).clip(-0.95, 10.0)

spikes = df_q4[df_q4["vol_z"] >= 2.0]
non_spikes = df_q4[df_q4["vol_z"] < 2.0]

spike_1d = float(spikes["fwd_1d_ret"].mean()) if len(spikes) else np.nan
nonspike_1d = float(non_spikes["fwd_1d_ret"].mean()) if len(non_spikes) else np.nan
spike_5d = float(spikes["fwd_5d_ret"].mean()) if len(spikes) else np.nan
nonspike_5d = float(non_spikes["fwd_5d_ret"].mean()) if len(non_spikes) else np.nan

plt.figure(figsize=(8, 4.5))
labels = ["Spike (z>=2) 1D", "Normal 1D", "Spike (z>=2) 5D", "Normal 5D"]
vals = [spike_1d * 100, nonspike_1d * 100, spike_5d * 100, nonspike_5d * 100]
plt.bar(labels, vals)
plt.axhline(0, color="black", linewidth=0.8)
plt.title("Q4: Average Forward Return After Volume Spikes vs Normal Days")
plt.ylabel("Mean Forward Return (%)")
plt.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(out_dir / "q4_volume_spikes.png", dpi=150)
plt.close()

top_gap_name = top_gap_sectors.iloc[0]["sector"] if len(top_gap_sectors) else "N/A"

summary_md = f"""# Summary of Q2, Q3, and Q4 Results & Methodology (Updated & Cleaned)

## Methodology & Defect Handling
1. **Defect Handling (`JASURBEK/defects_log.md`):**
   - **Empty financial columns:** `0` non-null rows across 8 financial statement fields; excluded from Q2–Q4 calculations.
   - **Extreme single-day jumps:** `{extreme_jump_cnt:,}` rows with `|r| > 1000%` clipped to `[-0.95, 10.0]` (`ret_clean`).
   - **Corrupted/dirty `sector` strings:** Stripped report suffixes (`{dirty_report_cnt:,}` rows) and isolated `{corrupted_sec_cnt:,}` malformed sector strings under `Invalid_Sector`.
2. **Sector Daily Returns:** Computed stock daily returns and aggregated by `(date, sector)` using positive market-cap weights (`market_cap_100mn > 0`) with equal-weight fallback.
3. **Q2 (Sector Dispersion & Gap):** Calculated daily cross-sectional standard deviation (`dispersion_std`), mean absolute deviation (`dispersion_mad`), and max-minus-min spread across cleaned sectors (`{len(disp_daily)}` dates). Saved: `JASURBEK/q2_dispersion.png`.
4. **Q3 (Sector Correlation & Extreme Days):** Calculated pairwise Pearson correlations across cleaned sectors overall and during extreme market days (bottom 10% `<= {q10*100:.2f}%` or top 10% `>= {q90*100:.2f}%`) vs. normal days. Saved: `JASURBEK/q3_correlation.png`.
5. **Q4 (Volume Spikes & Forward Returns):** Defined volume spikes as 20-day rolling `vol_z >= 2.0` (`{len(spikes):,}` spike rows vs. `{len(non_spikes):,}` normal rows) and compared average `1D` and `5D` forward returns. Saved: `JASURBEK/q4_volume_spikes.png`.

## Key Results Table

| Question / Metric | Value | Notes |
|---|---|---|
| **Q2: Mean Daily Sector Dispersion (Std)** | `{disp_daily['dispersion_std'].mean()*100:.3f}%` | Across `{len(disp_daily)}` trading dates |
| **Q2: Mean Daily Sector Dispersion (MAD)** | `{disp_daily['dispersion_mad'].mean()*100:.3f}%` | Robust cross-sector spread |
| **Q2: Mean Daily Max-Min Sector Gap** | `{disp_daily['max_minus_min_gap'].mean()*100:.3f}%` | Top gap sector (cleaned): `{top_gap_name}` |
| **Q3: Overall Mean Pairwise Correlation** | `{avg_pairwise_corr:.4f}` | Median: `{median_pairwise_corr:.4f}` |
| **Q3: Extreme Days vs Normal Days Corr** | `{extreme_corr:.4f}` vs `{normal_corr:.4f}` | Extreme days count: `{len(extreme_idx)}` |
| **Q4: Mean 1D Forward Return (Spike vs Normal)** | `{spike_1d*100:.3f}%` vs `{nonspike_1d*100:.3f}%` | Spike events (`z >= 2`): `{len(spikes):,}` |
| **Q4: Mean 5D Forward Return (Spike vs Normal)** | `{spike_5d*100:.3f}%` vs `{nonspike_5d*100:.3f}%` | Normal events (`z < 2`): `{len(non_spikes):,}` |
"""
(out_dir / "summary_q2_q4.md").write_text(summary_md, encoding="utf-8")
print(summary_md)
