import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

SNAP_PATH = Path("JASURBEK/backup_snapshots.parquet")
if not SNAP_PATH.exists():
    SNAP_PATH = Path("data/processed/snapshots.parquet")

EARN_PATH = Path("JASURBEK/earnings_parsed.parquet")
OUT_DIR = Path("JASURBEK")
OUT_DIR.mkdir(parents=True, exist_ok=True)
plt.rcParams["axes.unicode_minus"] = False

KRX_TO_EN = {
    "Uiryu": "Apparel & Textiles",
    "Seomyu,Uiryu,Sinbal,Hohwapum": "Textiles, Apparel, Footwear & Luxury Goods",
    "Jadongcha": "Automobiles",
    "Jadongchabupum": "Auto Parts",
    "Eunhaeng": "Banks",
    "Saengmulgonghak": "Biotechnology",
    "Hwanhak": "Chemicals",
    "Hwahak": "Chemicals",
    "Geonseol": "Construction",
    "Geonchukjapum": "Building Products",
    "Geonchukjaje": "Building Materials",
    "Jeongi": "Electric Utilities",
    "Jeongijangbi": "Electrical Equipment",
    "Jeongijepum": "Electrical Products",
    "Jeonjajepum": "Electronic Products",
    "Jeonjajangbiwagigi": "Electronic Equipment & Instruments",
    "Enterteineomeonteu": "Entertainment",
    "Yeonghwatekeu": "Film & Media Technology",
    "Eumsikryo": "Food & Beverages",
    "Sikpum": "Food Products",
    "Sikpumgwagibonsikryopumsomae": "Food & Staples Retailing",
    "Eumryo": "Beverages",
    "Gaseu": "Gas Utilities",
    "Geonganggwanrigisul": "Healthcare Technology",
    "Geonganggwanrijangbiwayongpum": "Healthcare Equipment & Supplies",
    "Geonganggwanrieopchemitseobiseu": "Healthcare Providers & Services",
    "Saengmyeonggwahakdogumitseobiseu": "Life Sciences Tools & Services",
    "Saneobjaepum": "Industrial Products",
    "Saneopjaepum": "Industrial Products",
    "Saneopgigye": "Industrial Machinery",
    "Saneopseobiseuwagonggeuppum": "Commercial Services & Supplies",
    "Boheom": "Insurance",
    "Saengmyeongboheom": "Life Insurance",
    "Sonhaeboheom": "Property & Casualty Insurance",
    "Inteonetgwakatalrogeusomae": "Internet & Catalog Retail",
    "ITseobiseu": "IT Services",
    "Lejeo": "Leisure Products",
    "Hotel,Leseutolang,Lejeo": "Hotels, Restaurants & Leisure",
    "Gigye": "Machinery",
    "Midiueo": "Media",
    "Yangbanghyangmidieowaseobiseu": "Interactive Media & Services",
    "Geumsok": "Metals & Mining",
    "Cheolgang": "Steel",
    "Bokhapyutilriti": "Multi-Utilities",
    "Bokhapsaneop": "Industrial Conglomerates",
    "Bicheolgeumsok": "Non-ferrous Metals",
    "Gita": "Other",
    "Gitageumyung": "Diversified Financial Services",
    "ChangupTuja": "Venture Capital & Private Equity",
    "Changuptuja": "Venture Capital & Private Equity",
    "Jongimokjae": "Paper & Forest Products",
    "Jongiwamokjae": "Paper & Forest Products",
    "Pojangjae": "Containers & Packaging",
    "Jeyak": "Pharmaceuticals",
    "Budongsan": "Real Estate",
    "Yutong": "Distribution & Wholesale",
    "Baekhwajeomgwailbansangjeom": "Department Stores & General Retail",
    "Jeonmunsomae": "Specialty Retail",
    "Panmaeeopche": "Distributors",
    "Muyeokhoesawapanmaeeopche": "Trading Companies & Distributors",
    "Sikeuritiseo": "Security Services",
    "Bandochewabandochejangbi": "Semiconductors & Semiconductor Equipment",
    "Jeungkwon": "Securities & Brokerage",
    "Joseon": "Shipbuilding",
    "Swot": "Software",
    "Sopeuteuweeo": "Software",
    "Tongsin": "Telecommunications",
    "Tongsinjangbi": "Communications Equipment",
    "Museontongsinseobiseu": "Wireless Telecommunication Services",
    "Yuseontongsinseobiseu": "Diversified Telecommunication Services",
    "Unso": "Transportation",
    "Unsonginpeura": "Transportation Infrastructure",
    "Hanggonghwamulunsuwamullyu": "Air Freight & Logistics",
    "Hanggongsa": "Airlines",
    "Haeyang": "Marine Transportation",
    "Dorowacheoldo": "Road & Rail",
    "Ujuhanggonggwagukbang": "Aerospace & Defense",
    "Bijeon": "Vision Technology",
    "Munguryu": "Stationery & Office Supplies",
    "Kadeu": "Consumer Finance & Cards",
    "Keompyuteowajubyeongigi": "Computers & Peripherals",
    "Eneojijangbimitseobiseu": "Energy Equipment & Services",
    "Seokyuwasoktan": "Oil, Gas & Consumable Fuels",
    "Seokyuwagaseu": "Oil & Gas",
    "Hwajangpum": "Cosmetics & Personal Care",
    "Gajeongyongpum": "Household Durables",
    "Gajeongyonggigiwayongpum": "Household Appliances & Products",
    "Gaebyeolsaneop": "Specialized Industries",
    "Gyoyukseobiseu": "Education Services",
    "Dispeullei": "Display Technology",
    "Dispeulleijangbiwabupum": "Display Equipment & Components",
    "Samuyongjeonjajepum": "Office Electronics",
    "Samseongjunggongeop": "Heavy Industries",
    "Rejeoyongjangbiwajepum": "Leisure Equipment & Products",
}

def to_en_sector(s: str) -> str:
    s = str(s).strip()
    if s in KRX_TO_EN:
        return KRX_TO_EN[s]
    low = s.lower()
    for k, v in KRX_TO_EN.items():
        if k.lower() == low:
            return v
    return s.replace("_", " ").strip().title()

snap = pd.read_parquet(SNAP_PATH)
snap["stock_code"] = snap["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(snap["stock_code"].astype(str))
raw_sec = (
    snap["sector"].astype(str)
    .str.replace(r"\s*Jaemujeongbo.*$", "", regex=True)
    .str.replace(r"\s*Bungi\s*Gijun.*$", "", regex=True)
    .str.replace(r"\s*~.*$", "", regex=True)
    .str.strip()
)
bad = raw_sec.isin(["", "None", "nan", "NaN", "NULL", "Invalid_Sector"]) | raw_sec.str.contains(r"%|Pokdeung|Doyota", case=False, regex=True, na=False)
snap["sector_en"] = np.where(bad, "Other", raw_sec.map(to_en_sector))
snap["date_dt"] = pd.to_datetime(snap["date"], errors="coerce")
snap = snap.dropna(subset=["date_dt", "close_price"]).sort_values(["stock_code", "date_dt"])
snap = snap[snap["close_price"] > 0].copy()
snap["ret"] = snap.groupby("stock_code")["close_price"].pct_change().clip(-0.95, 10.0)

earn = pd.read_parquet(EARN_PATH)
earn["stock_code"] = earn["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(earn["stock_code"].astype(str))
earn["date_dt"] = pd.to_datetime(earn["date"], errors="coerce")
earn = earn.dropna(subset=["date_dt"]).sort_values(["stock_code", "date_dt"])

drop_cols = [c for c in ["revenue", "operating_profit", "operating_margin", "roe", "debt_ratio", "eps", "bps", "earnings_table_hash"] if c in snap.columns]
df = pd.merge(
    snap.drop(columns=drop_cols),
    earn.drop(columns=["date"], errors="ignore"),
    on=["stock_code", "date_dt"],
    how="left",
)
df = df.sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

calc_opm = np.where(
    df["operating_margin"].notna(),
    df["operating_margin"],
    np.where(df["revenue"].notna() & (df["revenue"] != 0) & df["operating_profit"].notna(), df["operating_profit"] / df["revenue"] * 100.0, np.nan),
)
df["opm_clean"] = pd.Series(calc_opm).clip(-100, 100)

# =========================================================================
# Q5: Operating Margin vs. Cumulative Return
# =========================================================================
sec_q5 = df.groupby("sector_en", as_index=False).agg(
    mean_opm=("opm_clean", "mean"),
    opm_early=("opm_clean", lambda x: x.dropna().iloc[:20].mean() if len(x.dropna()) >= 5 else np.nan),
    opm_late=("opm_clean", lambda x: x.dropna().iloc[-20:].mean() if len(x.dropna()) >= 5 else np.nan),
    cum_ret=("ret", lambda x: float((1.0 + x.dropna()).prod() - 1.0) if len(x.dropna()) > 0 else np.nan),
    n_obs=("ret", "count"),
)
sec_q5 = sec_q5[(sec_q5["n_obs"] >= 200) & sec_q5["mean_opm"].notna() & sec_q5["cum_ret"].notna()].copy()
sec_q5["opm_delta"] = sec_q5["opm_late"] - sec_q5["opm_early"]
q5_sec_corr = float(sec_q5["mean_opm"].corr(sec_q5["cum_ret"]))

stock_q5 = df.groupby(["sector_en", "stock_code"], as_index=False).agg(
    s_opm=("opm_clean", "mean"),
    s_ret=("ret", lambda x: float((1.0 + x.dropna()).prod() - 1.0) if len(x.dropna()) > 0 else np.nan),
)
within_corrs = []
pos_within_count = 0
for _, g in stock_q5.groupby("sector_en"):
    sub = g.dropna(subset=["s_opm", "s_ret"])
    if len(sub) >= 10 and sub["s_opm"].std() > 0 and sub["s_ret"].std() > 0:
        c_val = float(sub["s_opm"].corr(sub["s_ret"]))
        within_corrs.append(c_val)
        if c_val > 0:
            pos_within_count += 1
q5_within_mean = float(np.mean(within_corrs)) if within_corrs else np.nan

med_delta = sec_q5["opm_delta"].median()
med_early = sec_q5["opm_early"].median()
q5_improvers_ret = float(sec_q5[sec_q5["opm_delta"] >= med_delta]["cum_ret"].mean())
q5_high_start_ret = float(sec_q5[sec_q5["opm_early"] >= med_early]["cum_ret"].mean())

# =========================================================================
# Q6: Earnings Announcement Reaction Window (-10d .. +10d) & Beat vs. Miss
# =========================================================================
has_h = df["earnings_table_hash"].notna() & (df["earnings_table_hash"].astype(str).str.len() > 0)
df["prev_h"] = df.groupby("stock_code")["earnings_table_hash"].shift(1)
df["is_change"] = has_h & df["prev_h"].notna() & (df["earnings_table_hash"] != df["prev_h"])

df["op_surprise"] = np.where(
    df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna(),
    (df["operating_profit"] - df["op_est"]) / df["op_est"].abs(),
    np.nan,
)

# Relative offsets -10..+10 around change event
rel_cols = {}
for offset in range(-10, 11):
    col_name = f"ret_off_{offset}"
    if offset < 0:
        df[col_name] = df.groupby("stock_code")["ret"].shift(-offset)
    elif offset > 0:
        df[col_name] = df.groupby("stock_code")["ret"].shift(-offset)
    else:
        df[col_name] = df["ret"]
    rel_cols[offset] = col_name

ev_df = df[df["is_change"]].copy()
q6_n_events = len(ev_df)

# Cumulative return over [-10, -1] and [+1, +10]
pre_10_cols = [rel_cols[k] for k in range(-10, 0)]
post_10_cols = [rel_cols[k] for k in range(1, 11)]

ev_df["cum_10d_before"] = (1.0 + ev_df[pre_10_cols].fillna(0.0)).prod(axis=1) - 1.0
ev_df["cum_10d_after"] = (1.0 + ev_df[post_10_cols].fillna(0.0)).prod(axis=1) - 1.0

q6_pre10 = float(ev_df["cum_10d_before"].mean()) if q6_n_events > 0 else np.nan
q6_post10 = float(ev_df["cum_10d_after"].mean()) if q6_n_events > 0 else np.nan

beat_df = ev_df[ev_df["op_surprise"] > 0]
miss_df = ev_df[ev_df["op_surprise"] < 0]
q6_beat_post10 = float(beat_df["cum_10d_after"].mean()) if len(beat_df) > 0 else np.nan
q6_miss_post10 = float(miss_df["cum_10d_after"].mean()) if len(miss_df) > 0 else np.nan

# Cumulative path from -10 to +10
path_means = [float(ev_df[rel_cols[k]].mean()) if q6_n_events > 0 else 0.0 for k in range(-10, 11)]
cum_path_pct = list(np.cumsum(path_means) * 100.0)
daily_post_abs = [abs(x) for x in path_means[11:]]  # days +1..+10
total_post_abs = sum(daily_post_abs) if sum(daily_post_abs) > 0 else 1.0
cum_share_post = np.cumsum(daily_post_abs) / total_post_abs
days_80_reaction = int(np.searchsorted(cum_share_post, 0.80) + 1) if q6_n_events > 0 else 0

# =========================================================================
# Q7: Estimate Errors & Revisions by Sector
# =========================================================================
q7_df = df[df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna()].copy()
q7_df["err_signed"] = ((q7_df["operating_profit"] - q7_df["op_est"]) / q7_df["op_est"].abs()).clip(-5.0, 5.0)
q7_df["err_abs"] = q7_df["err_signed"].abs()

# Track estimate revisions over time for the same stock & estimate_period
q7_sorted = df[df["op_est"].notna() & df["estimate_period"].notna()].sort_values(["stock_code", "estimate_period", "date_dt"]).copy()
q7_sorted["prev_op_est"] = q7_sorted.groupby(["stock_code", "estimate_period"])["op_est"].shift(1)
q7_sorted["est_rev_pct"] = np.where(
    q7_sorted["prev_op_est"].notna() & (q7_sorted["prev_op_est"].abs() > 0),
    ((q7_sorted["op_est"] - q7_sorted["prev_op_est"]) / q7_sorted["prev_op_est"].abs()).clip(-3.0, 3.0),
    np.nan,
)

sec_q7 = q7_df.groupby("sector_en", as_index=False).agg(
    mae=("err_abs", "mean"),
    median_abs_err=("err_abs", "median"),
    signed_bias=("err_signed", "mean"),
    n_obs=("err_signed", "count"),
)
rev_by_sec = q7_sorted.groupby("sector_en", as_index=False).agg(
    mean_est_rev=("est_rev_pct", "mean"),
    n_rev=("est_rev_pct", "count"),
)
sec_q7 = pd.merge(sec_q7, rev_by_sec, on="sector_en", how="left")
sec_q7 = sec_q7[sec_q7["n_obs"] >= 30].sort_values("mae", ascending=False).reset_index(drop=True)

q7_overall_mae = float(q7_df["err_abs"].mean()) if len(q7_df) > 0 else np.nan
q7_overall_bias = float(q7_df["err_signed"].mean()) if len(q7_df) > 0 else np.nan
q7_overall_rev = float(q7_sorted["est_rev_pct"].mean()) if len(q7_sorted) > 0 else np.nan

# =========================================================================
# Q8: Debt Ratio vs. Return Volatility
# =========================================================================
mkt_series = df.groupby("date_dt")["ret"].mean()
drop_q10 = float(mkt_series.quantile(0.10))
drop_day_set = set(mkt_series[mkt_series <= drop_q10].index)
df["is_drop_day"] = df["date_dt"].isin(drop_day_set)

sec_q8 = df.groupby("sector_en", as_index=False).agg(
    mean_debt=("debt_ratio", "mean"),
    vol_all=("ret", "std"),
    vol_drop=("ret", lambda x: float(x[df.loc[x.index, "is_drop_day"]].std())),
    vol_ord=("ret", lambda x: float(x[~df.loc[x.index, "is_drop_day"]].std())),
    n_obs=("ret", "count"),
)
sec_q8 = sec_q8[(sec_q8["n_obs"] >= 200) & sec_q8["mean_debt"].notna()].copy()
sec_q8["debt_capped"] = sec_q8["mean_debt"].clip(0, 1000)
q8_corr = float(sec_q8["debt_capped"].corr(sec_q8["vol_all"])) if len(sec_q8) >= 3 else np.nan
q8_drop_vol = float(df[df["is_drop_day"]]["ret"].std())
q8_ord_vol = float(df[~df["is_drop_day"]]["ret"].std())

# =========================================================================
# Q9: PBR < 1 Over the 2.5 Years
# =========================================================================
pbr_calc = np.where(df["bps"].notna() & (df["bps"] > 0), df["close_price"] / df["bps"], np.nan)
df["pbr"] = pd.Series(pbr_calc).clip(0.01, 50.0)
df["is_low_pbr"] = df["pbr"] < 1.0
df["fwd_20d_ret"] = (df.groupby("stock_code")["close_price"].shift(-20) / df["close_price"] - 1.0).clip(-0.95, 10.0)

low_pbr_df = df[df["is_low_pbr"]].copy()
top10_low_pbr = low_pbr_df["sector_en"].value_counts().head(10)

pos_roe_20d = float(low_pbr_df[low_pbr_df["roe"] > 0]["fwd_20d_ret"].mean()) if (low_pbr_df["roe"] > 0).any() else np.nan
neg_roe_20d = float(low_pbr_df[low_pbr_df["roe"] <= 0]["fwd_20d_ret"].mean()) if (low_pbr_df["roe"] <= 0).any() else np.nan

ever_low_s = df.groupby("stock_code")["is_low_pbr"].any()
last_pbr_s = df.groupby("stock_code")["pbr"].last()
rec_ids = set(ever_low_s[ever_low_s & (last_pbr_s.reindex(ever_low_s.index) >= 1.0)].index)
rem_ids = set(ever_low_s[ever_low_s & (last_pbr_s.reindex(ever_low_s.index) < 1.0)].index)

rec_ret_mean = float(df[df["stock_code"].isin(rec_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean()) if rec_ids else np.nan
rem_ret_mean = float(df[df["stock_code"].isin(rem_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean()) if rem_ids else np.nan

# =========================================================================
# INDIVIDUAL CHARTS PER QUESTION (Stacked / Clear Color Guides / English)
# =========================================================================

# Q5 Chart
fig, ax = plt.subplots(figsize=(12, 6.5))
q5_p = sec_q5.head(15)
sc = ax.scatter(q5_p["mean_opm"], q5_p["cum_ret"] * 100, c=q5_p["opm_delta"].fillna(0), cmap="coolwarm", s=100, edgecolors="black")
for _, r in q5_p.iterrows():
    ax.annotate(r["sector_en"], (r["mean_opm"], r["cum_ret"] * 100), fontsize=8.5, xytext=(4, 3), textcoords="offset points")
cbar = fig.colorbar(sc, ax=ax)
cbar.set_label("Color Meaning: Red = Margin Improved, Blue = Margin Declined")
ax.set_title("Q5: Sector Operating Margin (%) vs. Cumulative Return (%)")
ax.set_xlabel("Mean Operating Margin (%)")
ax.set_ylabel("Cumulative Return (%)")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q5_margin_vs_return.png", dpi=165)
plt.close()

# Q6 Chart
fig, ax = plt.subplots(figsize=(12, 6))
offsets = list(range(-10, 11))
ax.plot(offsets, cum_path_pct, marker="o", color="#d62728", linewidth=2, label="Red Line: Cumulative Return Path (%) Around Table Change (Day 0)")
ax.axvline(0, color="black", linestyle="--", linewidth=1, label="Dashed Black: Earnings Table Change Date (Day 0)")
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title("Q6: Event Study Return Path (-10 to +10 Trading Days)")
ax.set_xlabel("Trading Days Relative to Earnings Table Change")
ax.set_ylabel("Cumulative Return (%)")
ax.legend(loc="best", frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q6_earnings_reaction.png", dpi=165)
plt.close()

# Q7 Chart
fig, ax = plt.subplots(figsize=(12, 6.5))
q7_p = sec_q7.head(12)
if len(q7_p) > 0:
    cols7 = ["#e45756" if v >= 0 else "#4c78a8" for v in q7_p["signed_bias"]]
    ax.barh(q7_p["sector_en"][::-1], q7_p["mae"][::-1] * 100, color=cols7[::-1])
    ax.legend(
        handles=[
            Patch(facecolor="#e45756", label="Red: Positive Signed Bias (Actual > Estimate)"),
            Patch(facecolor="#4c78a8", label="Blue: Negative Signed Bias (Actual < Estimate)"),
        ],
        loc="lower right",
        frameon=True,
    )
ax.set_title("Q7: Mean Absolute Estimate Error (%) Across Top 12 Sectors")
ax.set_xlabel("Mean Absolute Error (%)")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q7_estimate_errors.png", dpi=165)
plt.close()

# Q8 Chart
fig, ax = plt.subplots(figsize=(12, 6.5))
q8_p = sec_q8.head(14)
if len(q8_p) > 0:
    ax.scatter(q8_p["debt_capped"], q8_p["vol_all"] * 100, color="#1f77b4", label="Blue: All Trading Days Volatility (%)")
    ax.scatter(q8_p["debt_capped"], q8_p["vol_drop"] * 100, color="#d62728", marker="^", label="Red Triangle: Sharp-Drop Days Volatility (%)")
    ax.scatter(q8_p["debt_capped"], q8_p["vol_ord"] * 100, color="#2ca02c", marker="s", label="Green Square: Ordinary Days Volatility (%)")
    for _, r in q8_p.iterrows():
        ax.annotate(r["sector_en"], (r["debt_capped"], r["vol_all"] * 100), fontsize=8.5, xytext=(4, 3), textcoords="offset points")
ax.set_title("Q8: Debt Ratio (%) vs. Return Volatility (%) in Sharp-Drop vs. Ordinary Days")
ax.set_xlabel("Mean Debt Ratio (%, capped at 1000%)")
ax.set_ylabel("Daily Return Volatility (%)")
ax.legend(loc="upper right", frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q8_debt_volatility.png", dpi=165)
plt.close()

# Q9 Chart
fig, ax = plt.subplots(figsize=(12, 6.5))
if len(top10_low_pbr) > 0:
    ax.barh(top10_low_pbr.index[::-1], top10_low_pbr.values[::-1], color="#9467bd", label="Purple: PBR < 1 Observation Count")
    ax.legend(loc="lower right", frameon=True)
ax.set_title("Q9: Top 10 Sectors by PBR < 1 Observations Over the 2.5-Year Period")
ax.set_xlabel("Number of Observations with PBR < 1")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q9_low_pbr_analysis.png", dpi=165)
plt.close()

# Save comprehensive English report prepared for merging Q1-Q9 summaries later
full_md = f"""# Financial Statement Analysis (Q5–Q9) — Complete Results (English)

## Q5: Operating Margin vs. Cumulative Return
- **Sector-level correlation (mean operating margin vs. cumulative return):** `{q5_sec_corr:.4f}`
- **Within-sector mean correlation (stocks inside each sector):** `{q5_within_mean:.4f}` (`{pos_within_count}/{len(within_corrs)}` sectors positive)
- **Margin-improving sectors vs. initially high-margin sectors (mean cumulative return):** `{q5_improvers_ret*100:.2f}%` vs. `{q5_high_start_ret*100:.2f}%`
- **Chart & Color Guide (`JASURBEK/q5_margin_vs_return.png`):** Red = margin improved over period; Blue = margin declined.

## Q6: Earnings Announcement Reaction (-10d to +10d) & Beat vs. Miss
- **Detected earnings table change events:** `{q6_n_events:,}`
- **Cumulative return (-10 days before vs. +10 days after change):** `{q6_pre10*100:.2f}%` vs. `{q6_post10*100:.2f}%`
- **Approximate reaction completion window (80% of post-10d absolute move):** `{days_80_reaction}` trading days
- **Beat vs. Miss (+10d cumulative return):** `{q6_beat_post10*100 if pd.notna(q6_beat_post10) else 0:.2f}%` vs. `{q6_miss_post10*100 if pd.notna(q6_miss_post10) else 0:.2f}%`
- **Chart & Color Guide (`JASURBEK/q6_earnings_reaction.png`):** Red solid line = cumulative return path; Black dashed line = table change date (Day 0).

## Q7: Estimate Errors & Revisions by Sector
- **Overall Mean Absolute Error (MAE):** `{q7_overall_mae*100 if pd.notna(q7_overall_mae) else 0:.2f}%`
- **Overall Signed Bias (Actual vs. Estimate):** `{q7_overall_bias*100 if pd.notna(q7_overall_bias) else 0:.2f}%`
- **Mean sequential estimate revision:** `{q7_overall_rev*100 if pd.notna(q7_overall_rev) else 0:.2f}%`
- **Top error sectors (by MAE):**
"""
for _, r in sec_q7.head(5).iterrows():
    full_md += f"  - `{r['sector_en']}`: MAE `{r['mae']*100:.2f}%`, Signed Bias `{r['signed_bias']*100:.2f}%`, Mean Revision `{r['mean_est_rev']*100 if pd.notna(r['mean_est_rev']) else 0:.2f}%` (`n={int(r['n_obs'])})\n"

full_md += f"""- **Chart & Color Guide (`JASURBEK/q7_estimate_errors.png`):** Red bars = positive signed bias (`Actual > Estimate`); Blue bars = negative signed bias (`Actual < Estimate`).

## Q8: Debt Ratio vs. Return Volatility
- **Sector debt-to-volatility correlation:** `{q8_corr:.4f}`
- **Sharp-drop days vs. ordinary days daily return volatility:** `{q8_drop_vol*100:.2f}%` vs. `{q8_ord_vol*100:.2f}%`
- **Chart & Color Guide (`JASURBEK/q8_debt_volatility.png`):** Blue circle = all days volatility; Red triangle = sharp-drop days volatility; Green square = ordinary days volatility.

## Q9: PBR < 1 Over the 2.5 Years
- **Total PBR < 1 observations:** `{len(low_pbr_df):,}`
- **Top clustering sectors:** `{', '.join(top10_low_pbr.index[:5].tolist())}`
- **Positive ROE vs. Negative ROE 20-day forward return (when PBR < 1):** `{pos_roe_20d*100 if pd.notna(pos_roe_20d) else 0:.2f}%` vs. `{neg_roe_20d*100 if pd.notna(neg_roe_20d) else 0:.2f}%`
- **Recovered PBR stocks (`{len(rec_ids)}`) vs. Persistently low PBR stocks (`{len(rem_ids)}`) mean cumulative return:** `{rec_ret_mean*100 if pd.notna(rec_ret_mean) else 0:.2f}%` vs. `{rem_ret_mean*100 if pd.notna(rem_ret_mean) else 0:.2f}%`
- **Chart & Color Guide (`JASURBEK/q9_low_pbr_analysis.png`):** Purple bars = count of observations where PBR < 1.
"""

(OUT_DIR / "q5_q9_detailed_report.md").write_text(full_md, encoding="utf-8")
(OUT_DIR / "summary_q5_q9.md").write_text(full_md, encoding="utf-8")
print(full_md)
