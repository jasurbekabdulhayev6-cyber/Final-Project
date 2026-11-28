from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

src_path = Path("JASURBEK/backup_snapshots.parquet")
if not src_path.exists():
    src_path = Path("data/processed/snapshots.parquet")

out_dir = Path("JASURBEK")
out_dir.mkdir(parents=True, exist_ok=True)

plt.rcParams["axes.unicode_minus"] = False

df = pd.read_parquet(src_path)

# 1. Clean stock_code (6-digit code)
df["stock_code"] = (
    df["stock_code"]
    .astype(str)
    .str.extract(r"(\d{6})")[0]
    .fillna(df["stock_code"].astype(str).str.strip())
)

# 2. Clean sector names & remove report suffixes / corrupted strings
raw_sector = df["sector"].astype(str)
sec = (
    raw_sector
    .str.replace(r"\s*Jaemujeongbo.*$", "", regex=True)
    .str.replace(r"\s*Bungi\s*Gijun.*$", "", regex=True)
    .str.replace(r"\s*~.*$", "", regex=True)
    .str.replace(r"\s*-->.*$", "", regex=True)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)
bad_mask = (
    sec.isin(["", "None", "nan", "NaN", "NULL", "Invalid_Sector"])
    | sec.str.contains(r"%|\bPokdeung\b|\bDoyota\b", case=False, regex=True, na=False)
    | (sec.str.len() > 45)
)
df["sector"] = np.where(bad_mask, "Invalid_Sector", sec)

# 3. Complete 40-sector English dictionary (sorted alphabetically by English name)
SECTOR_TO_EN = {
    "Uiryu": "Apparel & Textiles",
    "Jadongcha": "Automobiles",
    "Jadongchabupum": "Auto Parts",
    "Eunhaeng": "Banks",
    "Saengmulgonghak": "Biotechnology",
    "Hwanhak": "Chemicals",
    "Geonseol": "Construction",
    "Jeongi": "Electric Power",
    "Jeongijangbi": "Electrical Equipment",
    "Jeongijepum": "Electrical Products",
    "Enterteineomeonteu": "Entertainment",
    "Yeonghwatekeu": "Film & Media Technology",
    "Eumsikryo": "Food & Beverages",
    "Gaseu": "Gas Utilities",
    "Geonganggwanrigisul": "Healthcare Technology",
    "Saneobjaepum": "Industrial Products",
    "Saneopjaepum": "Industrial Products",
    "Boheom": "Insurance",
    "Inteonetgwakatalrogeusomae": "Internet & Catalog Retail",
    "ITseobiseu": "IT Services",
    "Lejeo": "Leisure",
    "Gigye": "Machinery",
    "Midiueo": "Media",
    "Geumsok": "Metals",
    "Bokhapyutilriti": "Multi-Utilities",
    "Bicheolgeumsok": "Non-ferrous Metals",
    "Gita": "Other",
    "Jongimokjae": "Paper & Wood",
    "Jeyak": "Pharmaceuticals",
    "Budongsan": "Real Estate",
    "Yutong": "Distribution & Retail",
    "Sikeuritiseo": "Security Services",
    "Bandochewabandochejangbi": "Semiconductors & Semiconductor Equipment",
    "Jeungkwon": "Securities",
    "Joseon": "Shipbuilding",
    "Swot": "Software",
    "Tongsin": "Telecommunications",
    "Unso": "Transportation",
    "Ujuhanggonggwagukbang": "Aerospace & Defense",
    "Bijeon": "Vision Technology",
}

def to_english_sector(code_name: str) -> str:
    if code_name in SECTOR_TO_EN:
        return SECTOR_TO_EN[code_name]
    # Fallback: readable title case if an unmapped romanized string exists
    return code_name.replace("_", " ").strip().title()

df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date_dt", "close_price"]).sort_values(["stock_code", "date_dt"])
df = df[(df["close_price"] > 0) & (df["sector"] != "Invalid_Sector")].copy()

df["ret"] = df.groupby("stock_code")["close_price"].pct_change()
df = df.dropna(subset=["ret"])
df["ret_clean"] = df["ret"].clip(-0.95, 10.0)
df["w"] = df["market_cap_100mn"].where(df["market_cap_100mn"] > 0, np.nan)

def calc_sec_ret(g):
    sec_w = g["w"]
    if sec_w.notna().sum() > 0 and sec_w.sum() > 0:
        w_norm = sec_w.fillna(sec_w.mean()).clip(lower=0)
        if w_norm.sum() > 0:
            return float(np.average(g["ret_clean"], weights=w_norm))
    return float(g["ret_clean"].mean())

sec_daily = (
    df.groupby(["date_dt", "sector"], as_index=False)
    .apply(lambda g: pd.Series({"sec_ret": calc_sec_ret(g)}), include_groups=False)
)

# ==========================================================
# CHART 1: Q2 Dispersion (Color Meaning Clearly Shown)
# ==========================================================
disp_daily = (
    sec_daily.groupby("date_dt", as_index=False)
    .agg(
        dispersion_std=("sec_ret", "std"),
        dispersion_mad=("sec_ret", lambda x: float(np.mean(np.abs(x - np.mean(x))))),
    )
    .sort_values("date_dt")
)

fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(
    disp_daily["date_dt"],
    disp_daily["dispersion_std"] * 100,
    color="#1f77b4",
    linewidth=1.5,
    label="Blue: Cross-Sector Std Dev (%) — total dispersion across sectors",
)
ax.plot(
    disp_daily["date_dt"],
    disp_daily["dispersion_mad"] * 100,
    color="#ff7f0e",
    linewidth=1.5,
    alpha=0.9,
    label="Orange: Cross-Sector MAD (%) — robust median-based spread",
)
ax.set_title("Q2: Daily Cross-Sector Return Dispersion (Blue = Std Dev, Orange = MAD)")
ax.set_xlabel("Trading Date")
ax.set_ylabel("Dispersion (%)")
ax.legend(loc="upper right", frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out_dir / "q2_dispersion.png", dpi=160)
plt.close()

# ==========================================================
# QUESTION 3: Sector Correlation & Extreme Days (English Only)
# ==========================================================
piv_ret = sec_daily.pivot(index="date_dt", columns="sector", values="sec_ret").sort_index()
q3_raw_sectors = list(piv_ret.columns)

corr_matrix = piv_ret.corr()
upper_vals = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)).stack()
avg_corr = float(upper_vals.mean())
med_corr = float(upper_vals.median())

mkt_series = piv_ret.mean(axis=1).dropna()
q10 = float(mkt_series.quantile(0.10))
q90 = float(mkt_series.quantile(0.90))
extreme_idx = mkt_series[(mkt_series <= q10) | (mkt_series >= q90)].index
normal_idx = mkt_series.index.difference(extreme_idx)

def regime_corr(idx):
    sub = piv_ret.loc[piv_ret.index.intersection(idx)]
    if len(sub) < 3:
        return np.nan
    c = sub.corr()
    vals = c.where(np.triu(np.ones(c.shape), k=1).astype(bool)).stack()
    return float(vals.mean())

ext_corr = regime_corr(extreme_idx)
norm_corr = regime_corr(normal_idx)

top12_raw = (
    piv_ret.std(axis=0)
    .dropna()
    .sort_values(ascending=False)
    .head(12)
    .index
    .tolist()
)
sub_corr = piv_ret[top12_raw].corr()
labels_en = [to_english_sector(s) for s in top12_raw]

fig, ax = plt.subplots(figsize=(11, 8.8))
im = ax.imshow(sub_corr.values, aspect="auto", vmin=-1, vmax=1, cmap="coolwarm")
cbar = fig.colorbar(im, ax=ax)
cbar.set_label("Color Meaning: Red = +1 (Positive), White = 0 (None), Blue = -1 (Negative)")
ax.set_xticks(range(len(labels_en)))
ax.set_xticklabels(labels_en, rotation=45, ha="right", fontsize=9)
ax.set_yticks(range(len(labels_en)))
ax.set_yticklabels(labels_en, fontsize=9)
ax.set_title("Q3: Sector Return Correlation Matrix — Top 12 Sectors (Red=+1, White=0, Blue=-1)")
plt.tight_layout()
plt.savefig(out_dir / "q3_correlation.png", dpi=160)
plt.close()

# ==========================================================
# CHART 3: Q4 Volume Spikes & Forward Returns (Color Meaning)
# ==========================================================
df_q4 = df.copy()
g_mean = df_q4.groupby("stock_code")["volume"].transform(lambda s: s.rolling(20, min_periods=5).mean())
g_std = df_q4.groupby("stock_code")["volume"].transform(lambda s: s.rolling(20, min_periods=5).std())
df_q4["vol_z"] = (df_q4["volume"] - g_mean) / g_std.replace(0, np.nan)
df_q4["fwd_1d_ret"] = df_q4.groupby("stock_code")["ret_clean"].shift(-1)
df_q4["fwd_5d_ret"] = (
    df_q4.groupby("stock_code")["close_price"].shift(-5) / df_q4["close_price"] - 1.0
).clip(-0.95, 10.0)

spikes = df_q4[df_q4["vol_z"] >= 2.0]
non_spikes = df_q4[df_q4["vol_z"] < 2.0]

spike_1d = float(spikes["fwd_1d_ret"].mean())
nonspike_1d = float(non_spikes["fwd_1d_ret"].mean())
spike_5d = float(spikes["fwd_5d_ret"].mean())
nonspike_5d = float(non_spikes["fwd_5d_ret"].mean())

fig, ax = plt.subplots(figsize=(9.5, 5.2))
x_pos = np.arange(4)
vals = [spike_1d * 100, nonspike_1d * 100, spike_5d * 100, nonspike_5d * 100]
bar_colors = ["#d62728", "#7f7f7f", "#2ca02c", "#aec7e8"]
ax.bar(x_pos, vals, color=bar_colors)
ax.axhline(0, color="black", linewidth=0.9)
ax.set_xticks(x_pos)
ax.set_xticklabels([
    "1D After Spike\n(z >= 2.0)",
    "1D Normal Day\n(z < 2.0)",
    "5D After Spike\n(z >= 2.0)",
    "5D Normal Day\n(z < 2.0)",
])
ax.set_ylabel("Mean Forward Return (%)")
ax.set_title("Q4: Forward Returns After Volume Spikes vs Normal Days")
ax.grid(True, axis="y", alpha=0.3)

legend_handles = [
    Patch(facecolor="#d62728", label="Red: 1-Day return after Volume Spike (z >= 2.0)"),
    Patch(facecolor="#7f7f7f", label="Gray: 1-Day return on Normal day (z < 2.0)"),
    Patch(facecolor="#2ca02c", label="Green: 5-Day return after Volume Spike (z >= 2.0)"),
    Patch(facecolor="#aec7e8", label="Light Blue: 5-Day return on Normal day (z < 2.0)"),
]
ax.legend(handles=legend_handles, loc="upper left", fontsize=8.5, frameon=True)
plt.tight_layout()
plt.savefig(out_dir / "q4_volume_spikes.png", dpi=160)
plt.close()

# Reorder participating Q3 sectors alphabetically by English sector name
ordered_pairs = sorted(
    [(to_english_sector(s), s) for s in q3_raw_sectors],
    key=lambda pair: pair[0].lower()
)

table_rows = [
    "| # | English Sector Name | Cleaned Source Label |",
    "|---|---|---|",
]
for idx, (en_name, raw_s) in enumerate(ordered_pairs, 1):
    table_rows.append(f"| {idx} | **{en_name}** | `{raw_s}` |")

q3_md = f"""# Question 3: Sector Correlation & Extreme Market Days (English)

## Key Findings
- **Participating Q3 sectors:** `{len(ordered_pairs)}` (sorted alphabetically by English sector name)
- **Overall mean / median pairwise Pearson correlation:** `{avg_corr:.4f}` / `{med_corr:.4f}`
- **Extreme market days (`<= {q10*100:.2f}%` or `>= {q90*100:.2f}%`) mean correlation:** `{ext_corr:.4f}` (`{len(extreme_idx)}` trading days)
- **Normal trading days mean correlation:** `{norm_corr:.4f}` (`{len(normal_idx)}` trading days)

## Color Legend for All Charts
- **`JASURBEK/q2_dispersion.png`:**
  - **Blue line:** Cross-sector return standard deviation (`%`) — captures full dispersion including sharp sector moves.
  - **Orange line:** Cross-sector mean absolute deviation / MAD (`%`) — captures robust typical spread across sectors.
- **`JASURBEK/q3_correlation.png` (`coolwarm` heatmap):**
  - **Red (`+1.0`):** Strong positive return correlation between two sectors.
  - **White (`0.0`):** Zero linear correlation between two sectors.
  - **Blue (`-1.0`):** Strong negative return correlation between two sectors.
- **`JASURBEK/q4_volume_spikes.png`:**
  - **Red bar:** Mean 1-day forward return after a volume spike (`20-day rolling z-score >= 2.0`).
  - **Gray bar:** Mean 1-day forward return on normal volume days (`z < 2.0`).
  - **Green bar:** Mean 5-day forward return after a volume spike (`z >= 2.0`).
  - **Light blue bar:** Mean 5-day forward return on normal volume days (`z < 2.0`).

## Participating Q3 Sectors (Sorted Alphabetically in English)

""" + "\n".join(table_rows) + "\n"

(out_dir / "q3_english_and_charts.md").write_text(q3_md, encoding="utf-8")
(out_dir / "q3_only.md").write_text(q3_md, encoding="utf-8")
print(q3_md)
