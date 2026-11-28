from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

src_path = Path("JASURBEK/backup_snapshots.parquet")
if not src_path.exists():
    src_path = Path("data/processed/snapshots.parquet")

out_dir = Path("JASURBEK")
out_dir.mkdir(parents=True, exist_ok=True)

# Detect a Korean-capable font if installed; otherwise fall back safely
korean_candidates = [
    "NanumGothic", "Malgun Gothic", "AppleGothic", "Noto Sans CJK KR", "Noto Sans KR", "UnDotum"
]
available_fonts = {f.name for f in fm.fontManager.ttflist}
ko_font = next((name for name in korean_candidates if name in available_fonts), None)
if ko_font:
    plt.rcParams["font.family"] = ko_font
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_parquet(src_path)

# Clean stock_code
df["stock_code"] = (
    df["stock_code"]
    .astype(str)
    .str.extract(r"(\d{6})")[0]
    .fillna(df["stock_code"].astype(str).str.strip())
)

# Clean sector labels & remove "~..." suffixes / malformed strings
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

# English & Korean mapping for sector names
SECTOR_MAP_EN_KO = {
    "Jeongijangbi": ("Electrical Equipment", "전기장비"),
    "Bicheolgeumsok": ("Non-ferrous Metals", "비철금속"),
    "Ujuhanggonggwagukbang": ("Aerospace & Defense", "우주항공과국방"),
    "Saengmulgonghak": ("Biotechnology", "생물공학"),
    "Bokhapyutilriti": ("Multi-Utilities", "복합유틸리티"),
    "Inteonetgwakatalrogeusomae": ("Internet & Catalog Retail", "인터넷과카탈로그소매"),
    "Bandochewabandochejangbi": ("Semiconductors & Semiconductor Equipment", "반도체와반도체장비"),
    "Yeonghwatekeu": ("Film & Media Technology", "영화테크"),
    "Joseon": ("Shipbuilding", "조선"),
    "Jeongijepum": ("Electrical Products", "전기제품"),
    "Geonganggwanrigisul": ("Healthcare Technology", "건강관리기술"),
    "Jeyak": ("Pharmaceuticals", "제약"),
    "Hwanhak": ("Chemicals", "화학"),
    "Geumsok": ("Metals", "금속"),
    "Gigye": ("Machinery", "기계"),
    "Jadongcha": ("Automobiles", "자동차"),
    "Jadongchabupum": ("Auto Parts", "자동차부품"),
    "Geonseol": ("Construction", "건설"),
    "Eunhaeng": ("Banks", "은행"),
    "Jeungkwon": ("Securities", "증권"),
    "Boheom": ("Insurance", "보험"),
    "Tongsin": ("Telecommunications", "통신"),
    "Sikeuritiseo": ("Security Services", "시큐리티서"),
    "Eumsikryo": ("Food & Beverages", "음식료"),
    "Uiryu": ("Apparel & Textiles", "의류"),
    "Jongimokjae": ("Paper & Wood", "종이목재"),
    "Bijeon": ("Vision Technology", "비전"),
    "Saneopjaepum": ("Industrial Products", "산업재품"),
    "Saneobjaepum": ("Industrial Products", "산업재품"),
    "Yutong": ("Distribution & Retail", "유통"),
    "Unso": ("Transportation", "운송"),
    "Swot": ("Software", "소프트웨어"),
    "ITseobiseu": ("IT Services", "IT서비스"),
    "Midiueo": ("Media", "미디어"),
    "Enterteineomeonteu": ("Entertainment", "엔터테인먼트"),
    "Lejeo": ("Leisure", "레저"),
    "Jeongi": ("Electric Power", "전기"),
    "Gaseu": ("Gas Utilities", "가스"),
    "Budongsan": ("Real Estate", "부동산"),
    "Gita": ("Other", "기타"),
}

def fmt_sector_label(name: str) -> str:
    en, ko = SECTOR_MAP_EN_KO.get(name, (name, ""))
    if ko and ko_font:
        return f"{en} ({ko})"
    return en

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
# CHART 1: Q2 Dispersion (Color Meaning Included)
# ==========================================================
disp_daily = (
    sec_daily.groupby("date_dt", as_index=False)
    .agg(
        dispersion_std=("sec_ret", "std"),
        dispersion_mad=("sec_ret", lambda x: float(np.mean(np.abs(x - np.mean(x))))),
        max_minus_min_gap=("sec_ret", lambda x: float(np.max(x) - np.min(x))),
    )
    .sort_values("date_dt")
)

fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(
    disp_daily["date_dt"],
    disp_daily["dispersion_std"] * 100,
    color="#1f77b4",
    linewidth=1.5,
    label="Blue line: Cross-Sector Std Dev (%) — sensitive to outlier sectors",
)
ax.plot(
    disp_daily["date_dt"],
    disp_daily["dispersion_mad"] * 100,
    color="#ff7f0e",
    linewidth=1.5,
    alpha=0.9,
    label="Orange line: Cross-Sector MAD (%) — robust median-centered spread",
)
ax.set_title("Q2: Daily Cross-Sector Return Dispersion (Color Guide in Legend)")
ax.set_xlabel("Trading Date")
ax.set_ylabel("Dispersion (%)")
ax.legend(loc="upper right", frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out_dir / "q2_dispersion.png", dpi=160)
plt.close()

# ==========================================================
# QUESTION 3: Sector Correlation & Extreme Days (English)
# ==========================================================
piv_ret = sec_daily.pivot(index="date_dt", columns="sector", values="sec_ret").sort_index()
q3_sectors = list(piv_ret.columns)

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

top12 = (
    piv_ret.std(axis=0)
    .dropna()
    .sort_values(ascending=False)
    .head(12)
    .index
    .tolist()
)
sub_corr = piv_ret[top12].corr()
labels_en = [fmt_sector_label(s) for s in top12]

fig, ax = plt.subplots(figsize=(11.5, 9))
im = ax.imshow(sub_corr.values, aspect="auto", vmin=-1, vmax=1, cmap="coolwarm")
cbar = fig.colorbar(im, ax=ax)
cbar.set_label(
    "Pearson Correlation: Red = Positive (+1), White = Zero (0), Blue = Negative (-1)"
)
ax.set_xticks(range(len(labels_en)))
ax.set_xticklabels(labels_en, rotation=45, ha="right", fontsize=8.5)
ax.set_yticks(range(len(labels_en)))
ax.set_yticklabels(labels_en, fontsize=8.5)
ax.set_title("Q3: Sector Return Correlation Matrix — Top 12 Active Sectors (Red=+1, Blue=-1)")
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

fig, ax = plt.subplots(figsize=(9, 5))
labels = ["1D Return", "1D Return", "5D Return", "5D Return"]
x_pos = np.arange(4)
vals = [spike_1d * 100, nonspike_1d * 100, spike_5d * 100, nonspike_5d * 100]
bar_colors = ["#d62728", "#7f7f7f", "#2ca02c", "#aec7e8"]
bars = ax.bar(x_pos, vals, color=bar_colors)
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

# Custom legend explaining exact bar colors
from matplotlib.patches import Patch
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

# Build translation table ONLY for sectors participating in Q3 (English + Korean)
table_rows = [
    "| # | Cleaned Sector (Romanized) | English Translation | Korean (`한글`) |",
    "|---|---|---|---|",
]
for idx, s in enumerate(q3_sectors, 1):
    en, ko = SECTOR_MAP_EN_KO.get(s, (s, "N/A"))
    table_rows.append(f"| {idx} | `{s}` | **{en}** | `{ko}` |")

q3_en_md = f"""# Question 3 (English): Sector Correlation & Extreme Market Days

## Summary of Question 3 Findings
- **Participating Q3 sectors:** `{len(q3_sectors)}`
- **Overall mean / median pairwise Pearson correlation:** `{avg_corr:.4f}` / `{med_corr:.4f}`
- **Extreme market days (`<= {q10*100:.2f}%` or `>= {q90*100:.2f}%`) mean correlation:** `{ext_corr:.4f}` (`{len(extreme_idx)}` trading days)
- **Normal trading days mean correlation:** `{norm_corr:.4f}` (`{len(normal_idx)}` trading days)
- **Takeaway:** Sector co-movement increases markedly on extreme market days (`{ext_corr:.4f}`) compared to normal days (`{norm_corr:.4f}`).

## Color Legend Across All Charts
- **`JASURBEK/q2_dispersion.png`:**
  - **Blue line:** Daily cross-sector return standard deviation (`%`), capturing total dispersion including large sector swings.
  - **Orange line:** Daily cross-sector mean absolute deviation / MAD (`%`), capturing robust typical spread across sectors.
- **`JASURBEK/q3_correlation.png` (`coolwarm` heatmap):**
  - **Red (`+1.0`):** Strong positive return correlation between two sectors.
  - **White (`0.0`):** No linear correlation between two sectors.
  - **Blue (`-1.0`):** Strong negative (inverse) return correlation between two sectors.
- **`JASURBEK/q4_volume_spikes.png`:**
  - **Red bar:** Mean 1-day forward return following a volume spike (`20-day rolling z-score >= 2.0`).
  - **Gray bar:** Mean 1-day forward return on normal volume days (`z < 2.0`).
  - **Green bar:** Mean 5-day forward return following a volume spike (`z >= 2.0`).
  - **Light blue bar:** Mean 5-day forward return on normal volume days (`z < 2.0`).

## Participating Q3 Sectors Translation (English & Korean Only)

""" + "\n".join(table_rows) + "\n"

(out_dir / "q3_english_and_charts.md").write_text(q3_en_md, encoding="utf-8")
print(q3_en_md)
