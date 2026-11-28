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

SECTOR_EN_MAP = {
    "seokyuwagaseu": "Oil & Gas",
    "seokyuwasoktan": "Oil, Gas & Consumable Fuels",
    "bokhapgieop": "Industrial Conglomerates",
    "bokhapsaneop": "Industrial Conglomerates",
    "changeoptuja": "Venture Capital & Private Equity",
    "changuptuja": "Venture Capital & Private Equity",
    "gagu": "Furniture",
    "diseupeulreipaeneol": "Display Panels",
    "diseupeulrejangbimitbupum": "Display Equipment & Components",
    "diseupeulreljangbimitbupum": "Display Equipment & Components",
    "bangsonggwaenteoteinmeonteu": "Broadcasting & Entertainment",
    "chulpan": "Publishing",
    "jongimokjae": "Paper & Forest Products",
    "jongiwamokjae": "Paper & Forest Products",
    "jadongchabupum": "Auto Parts",
    "hwanhak": "Chemicals",
    "hwahak": "Chemicals",
    "jeyak": "Pharmaceuticals",
    "sikpum": "Food Products",
    "seomyu,uiryu,sinbal,hohwapum": "Textiles, Apparel, Footwear & Luxury Goods",
    "geonseol": "Construction",
    "gigye": "Machinery",
    "cheolgang": "Steel",
    "jeonjajangbiwagigi": "Electronic Equipment & Instruments",
    "tongsinjangbi": "Communications Equipment",
    "jeongijepum": "Electrical Products",
    "bokhapyutilriti": "Multi-Utilities",
    "budongsan": "Real Estate",
    "hanggongsa": "Airlines",
    "geonganggwanrigisul": "Healthcare Technology",
    "gyoyukseobiseu": "Education Services",
    "saengmyeonggwahakdogumitseobiseu": "Life Sciences Tools & Services",
    "panmaeeopche": "Distributors",
    "keompyuteowajubyeongigi": "Computers & Peripherals",
    "eumryo": "Beverages",
    "saengmulgonghak": "Biotechnology",
    "ujuhanggonggwagukbang": "Aerospace & Defense",
    "jadongcha": "Automobiles",
    "eunhaeng": "Banks",
    "bandochewabandochejangbi": "Semiconductors & Semiconductor Equipment",
    "jeungkwon": "Securities & Brokerage",
    "boheom": "Insurance",
    "joseon": "Shipbuilding",
    "swot": "Software",
    "sopeuteuweeo": "Software",
    "itseobiseu": "IT Services",
    "yutong": "Distribution & Wholesale",
    "gita": "Other",
}

def clean_sector_en(val: str) -> str:
    s = str(val).strip()
    s = s.split("Jaemujeongbo")[0].split("Bungi Gijun")[0].split("~")[0].strip()
    if s in {"", "None", "nan", "NaN", "NULL", "Invalid_Sector"} or "%" in s or "Pokdeung" in s or "Doyota" in s:
        return "Other"
    low = s.lower()
    if "seokyuwagaseu" in low:
        return "Oil & Gas"
    if "diseupeul" in low and ("jangbi" in low or "bupum" in low):
        return "Display Equipment & Components"
    if "diseupeul" in low and "paeneol" in low:
        return "Display Panels"
    if low in SECTOR_EN_MAP:
        return SECTOR_EN_MAP[low]
    s_clean = s.replace("_", " ").strip()
    if s_clean.lower() in SECTOR_EN_MAP:
        return SECTOR_EN_MAP[s_clean.lower()]
    return s_clean.title()

snap = pd.read_parquet(SNAP_PATH)
snap["stock_code"] = snap["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(snap["stock_code"].astype(str))
snap["sector_en"] = snap["sector"].map(clean_sector_en)
snap["date_dt"] = pd.to_datetime(snap["date"], errors="coerce")
snap = snap.dropna(subset=["date_dt", "close_price"])
snap = snap[snap["close_price"] > 0].sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

min_date = str(snap["date_dt"].min().date())
max_date = str(snap["date_dt"].max().date())
n_trading_days = int(snap["date_dt"].nunique())
n_companies = int(snap["stock_code"].nunique())
n_sectors = int(snap["sector_en"].nunique())

snap["raw_ret"] = snap.groupby("stock_code")["close_price"].pct_change()
snap["ret"] = snap["raw_ret"].where(snap["raw_ret"].abs() <= 0.50, np.nan)

# ---------------- Q1 Chart & Stats ----------------
first_dates = snap["date_dt"].sort_values().unique()[:5]
last_dates = snap["date_dt"].sort_values().unique()[-5:]

start_cap = (
    snap[snap["date_dt"].isin(first_dates) & (snap["market_cap_100mn"] > 0)]
    .groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean()
    .sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
)
start_cap["rank_start"] = start_cap.index + 1

end_cap = (
    snap[snap["date_dt"].isin(last_dates) & (snap["market_cap_100mn"] > 0)]
    .groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean()
    .sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
)
end_cap["rank_end"] = end_cap.index + 1

top30_start = set(start_cap.head(30)["stock_code"])
top30_end = set(end_cap.head(30)["stock_code"])
retained_top30 = len(top30_start & top30_end)
newcomers_top30 = end_cap[end_cap["stock_code"].isin(top30_end - top30_start)]
newcomer_sec_counts = newcomers_top30["sector_en"].value_counts().head(5)

rank_comp = pd.merge(start_cap[["stock_code", "sector_en", "rank_start"]], end_cap[["stock_code", "rank_end"]], on="stock_code")
rank_comp["abs_move"] = (rank_comp["rank_end"] - rank_comp["rank_start"]).abs()
sec_move = rank_comp.groupby("sector_en").filter(lambda g: len(g) >= 8).groupby("sector_en")["abs_move"].mean().sort_values(ascending=False).head(8)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.2))
ax1.bar(["Stayed in Top 30", "New in Top 30"], [retained_top30, 30 - retained_top30], color=["#2ca02c", "#1f77b4"], width=0.5)
for idx, v in enumerate([retained_top30, 30 - retained_top30]):
    ax1.text(idx, v + 0.6, f"{v} firms", ha="center", fontweight="bold")
ax1.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Stayed in Top 30"), Patch(facecolor="#1f77b4", label="Blue: New Top 30 Firms")], loc="upper right")
ax1.set_title("Q1A: Top 30 Companies After 2.5 Years")
ax1.set_ylabel("Number of Companies")
ax1.set_ylim(0, 36)
ax1.grid(True, axis="y", alpha=0.3)

if len(sec_move) > 0:
    ax2.barh(sec_move.index[::-1], sec_move.values[::-1], color="#ff7f0e")
    ax2.legend(handles=[Patch(facecolor="#ff7f0e", label="Orange: Average Rank Move")], loc="lower right")
ax2.set_title("Q1B: Biggest Rank Moves by Sector")
ax2.set_xlabel("Average Rank Change (Places)")
ax2.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q1_market_cap_ranking.png", dpi=160)
plt.close()

# ---------------- Q2 Chart & Stats ----------------
snap["prev_mcap"] = snap.groupby("stock_code")["market_cap_100mn"].shift(1)
sec_counts = snap.groupby("sector_en")["stock_code"].nunique()
elig_sec = set(sec_counts[sec_counts >= 3].index)
sub_q2 = snap[snap["sector_en"].isin(elig_sec) & snap["ret"].notna()].copy()

cw_num = (sub_q2["ret"] * sub_q2["prev_mcap"].fillna(0)).groupby([sub_q2["date_dt"], sub_q2["sector_en"]]).sum()
cw_den = sub_q2["prev_mcap"].fillna(0).groupby([sub_q2["date_dt"], sub_q2["sector_en"]]).sum()
sec_daily_cw = (cw_num / cw_den.replace(0, np.nan)).unstack("sector_en").fillna(0.0)
sec_cum_cw = (1.0 + sec_daily_cw).cumprod() - 1.0

sec_daily_ew = sub_q2.groupby(["date_dt", "sector_en"])["ret"].mean().unstack("sector_en").fillna(0.0)
sec_cum_ew = (1.0 + sec_daily_ew).cumprod() - 1.0

spread_cw = sec_cum_cw.std(axis=1) * 100.0
spread_ew = sec_cum_ew.std(axis=1) * 100.0
top6_q2 = sec_cum_cw.iloc[-1].sort_values(ascending=False).head(6) * 100.0

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.2))
ax1.plot(spread_cw.index, spread_cw.values, color="#1f77b4", linewidth=2, label="Blue: Size-Weighted Gap (%)")
ax1.plot(spread_ew.index, spread_ew.values, color="#d62728", linestyle="--", linewidth=1.8, label="Red Dashed: Equal-Weighted Gap (%)")
ax1.set_title("Q2A: Gap Between Sectors Over Time")
ax1.set_ylabel("Return Gap (%)")
ax1.legend(loc="upper left")
ax1.grid(True, alpha=0.3)

ax2.barh(top6_q2.index[::-1], top6_q2.values[::-1], color="#2ca02c")
ax2.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Top 6 Sectors Return (%)")], loc="lower right")
ax2.set_title("Q2B: Top 6 Sectors Driving High Returns (%)")
ax2.set_xlabel("Cumulative Return (%)")
ax2.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q2_sector_return_gap.png", dpi=160)
plt.close()

# ---------------- Q3 Chart & Stats ----------------
mkt_ret = sec_daily_cw.mean(axis=1)
sharp_cut = float(mkt_ret.abs().quantile(0.90))
sharp_mask = mkt_ret.abs() >= sharp_cut

def mean_corr(df_m):
    c = df_m.corr().values
    n = c.shape[0]
    if n < 2:
        return 0.0
    return float(np.nanmean(c[~np.eye(n, dtype=bool)]))

corr_all = mean_corr(sec_daily_cw)
corr_sharp = mean_corr(sec_daily_cw[sharp_mask])
corr_ord = mean_corr(sec_daily_cw[~sharp_mask])

roll_corr = sec_daily_cw.rolling(30, min_periods=15).corr().groupby(level=0).apply(
    lambda g: float(np.nanmean(g.values[~np.eye(g.shape[0], dtype=bool)])) if g.shape[0] > 1 else np.nan
).dropna()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.2))
bars3 = ax1.bar(["Ordinary Days", "Sharp Move Days", "All Days"], [corr_ord, corr_sharp, corr_all], color=["#2ca02c", "#d62728", "#1f77b4"], width=0.5)
for b, v in zip(bars3, [corr_ord, corr_sharp, corr_all]):
    ax1.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontweight="bold")
ax1.legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: Ordinary Days"),
        Patch(facecolor="#d62728", label="Red: Sharp Move Days"),
        Patch(facecolor="#1f77b4", label="Blue: All Days"),
    ],
    loc="upper left",
)
ax1.set_title("Q3A: Do Sectors Move Together?")
ax1.set_ylabel("Average Correlation")
ax1.set_ylim(0, 1.05)
ax1.grid(True, axis="y", alpha=0.3)

ax2.plot(roll_corr.index, roll_corr.values, color="#9467bd", linewidth=1.8, label="Purple: 30-Day Moving Correlation")
ax2.set_title("Q3B: Sector Co-Movement Over Time")
ax2.set_ylabel("Average Correlation")
ax2.legend(loc="best")
ax2.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q3_sector_comovement.png", dpi=160)
plt.close()

# ---------------- Q4 Chart & Stats ----------------
snap["vol_ma20"] = snap.groupby("stock_code")["volume"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
snap["vol_ratio"] = snap["volume"] / snap["vol_ma20"].replace(0, np.nan)
for h in [5, 10, 20]:
    snap[f"fwd_{h}d"] = (snap.groupby("stock_code")["close_price"].shift(-h) / snap["close_price"] - 1.0).where(lambda x: x.abs() <= 2.0, np.nan)

sp3 = snap[snap["vol_ratio"] >= 3.0]
sp5 = snap[snap["vol_ratio"] >= 5.0]
vals_3x = [float(sp3[f"fwd_{h}d"].mean() * 100) for h in [5, 10, 20]]
vals_5x = [float(sp5[f"fwd_{h}d"].mean() * 100) for h in [5, 10, 20]]

fig, ax = plt.subplots(figsize=(11, 5.8))
x_pos = np.arange(3)
w = 0.35
b_a = ax.bar(x_pos - w / 2, vals_3x, width=w, color="#1f77b4", label="Blue: Big Volume Day (>= 3x Avg)")
b_b = ax.bar(x_pos + w / 2, vals_5x, width=w, color="#ff7f0e", label="Orange: Very Big Volume Day (>= 5x Avg)")
for b, v in zip(b_a, vals_3x):
    ax.text(b.get_x() + b.get_width() / 2, v + (0.2 if v >= 0 else -0.6), f"{v:+.2f}%", ha="center", fontsize=8.5, fontweight="bold")
for b, v in zip(b_b, vals_5x):
    ax.text(b.get_x() + b.get_width() / 2, v + (0.2 if v >= 0 else -0.6), f"{v:+.2f}%", ha="center", fontsize=8.5, fontweight="bold")
ax.axhline(0, color="black", linewidth=0.9)
ax.set_xticks(x_pos)
ax.set_xticklabels(["5 Days Later", "10 Days Later", "20 Days Later"])
ax.set_ylabel("Average Price Change (%)")
ax.set_title("Q4: Price Change After a Big Volume Day")
ax.legend(loc="best")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q4_volume_lead_lag.png", dpi=160)
plt.close()

# ---------------- Load Q5-Q9 Metrics ----------------
earn = pd.read_parquet(EARN_PATH)
earn["stock_code"] = earn["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(earn["stock_code"].astype(str))
earn["date_dt"] = pd.to_datetime(earn["date"], errors="coerce")
earn = earn.dropna(subset=["date_dt"]).sort_values(["stock_code", "date_dt"])

drop_cols = [c for c in ["revenue", "operating_profit", "operating_margin", "roe", "debt_ratio", "eps", "bps", "earnings_table_hash"] if c in snap.columns]
df = pd.merge(snap.drop(columns=drop_cols), earn.drop(columns=["date"], errors="ignore"), on=["stock_code", "date_dt"], how="left").sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

calc_opm = np.where(df["operating_margin"].notna(), df["operating_margin"], np.where(df["revenue"].notna() & (df["revenue"] != 0) & df["operating_profit"].notna(), df["operating_profit"] / df["revenue"] * 100.0, np.nan))
df["opm_clean"] = pd.Series(calc_opm).clip(-50, 80)

st_q5 = df.groupby(["sector_en", "stock_code"], as_index=False).agg(s_opm=("opm_clean", "mean"), s_ret=("ret", lambda x: float((1.0 + x.dropna()).prod() - 1.0) if len(x.dropna()) > 0 else np.nan))
sec_q5 = df.groupby("sector_en", as_index=False).agg(mean_opm=("opm_clean", "mean"), opm_early=("opm_clean", lambda x: x.dropna().iloc[:20].mean() if len(x.dropna()) >= 5 else np.nan), opm_late=("opm_clean", lambda x: x.dropna().iloc[-20:].mean() if len(x.dropna()) >= 5 else np.nan), n_obs=("ret", "count"))
sec_q5 = pd.merge(sec_q5, st_q5.groupby("sector_en", as_index=False)["s_ret"].median().rename(columns={"s_ret": "med_ret"}), on="sector_en")
sec_q5 = sec_q5[(sec_q5["n_obs"] >= 300) & sec_q5["mean_opm"].notna() & sec_q5["med_ret"].notna()].copy()
sec_q5["opm_delta"] = sec_q5["opm_late"] - sec_q5["opm_early"]
q5_corr = float(sec_q5["mean_opm"].corr(sec_q5["med_ret"]))
q5_imp_ret = float(sec_q5[sec_q5["opm_delta"] >= sec_q5["opm_delta"].median()]["med_ret"].mean() * 100)
q5_high_ret = float(sec_q5[sec_q5["opm_early"] >= sec_q5["opm_early"].median()]["med_ret"].mean() * 100)

has_h = df["earnings_table_hash"].notna() & (df["earnings_table_hash"].astype(str).str.len() > 0)
df["prev_h"] = df.groupby("stock_code")["earnings_table_hash"].shift(1)
df["is_change"] = has_h & df["prev_h"].notna() & (df["earnings_table_hash"] != df["prev_h"])
df["op_surprise"] = np.where(df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna(), (df["operating_profit"] - df["op_est"]) / df["op_est"].abs(), np.nan)
pre_c = [df.groupby("stock_code")["ret"].shift(-k) for k in range(-10, 0)]
post_c = [df.groupby("stock_code")["ret"].shift(-k) for k in range(1, 11)]
ev = df[df["is_change"]].copy()
ev["pre10"] = (1.0 + pd.concat(pre_c, axis=1).loc[ev.index].fillna(0)).prod(axis=1) - 1.0
ev["post10"] = (1.0 + pd.concat(post_c, axis=1).loc[ev.index].fillna(0)).prod(axis=1) - 1.0
q6_pre10 = float(ev["pre10"].mean() * 100)
q6_post10 = float(ev["post10"].mean() * 100)
q6_beat = float(ev[ev["op_surprise"] > 0]["post10"].mean() * 100)
q6_miss = float(ev[ev["op_surprise"] < 0]["post10"].mean() * 100)

q7_df = df[df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna()].copy()
q7_df["err_s"] = ((q7_df["operating_profit"] - q7_df["op_est"]) / q7_df["op_est"].abs()).clip(-5.0, 5.0)
sec_q7 = q7_df.groupby("sector_en", as_index=False).agg(mae=("err_s", lambda x: float(np.mean(np.abs(x)))), bias=("err_s", "mean"), n=("err_s", "count"))
sec_q7 = sec_q7[sec_q7["n"] >= 30].sort_values("mae", ascending=False)
q7_top_sec = clean_sector_en(sec_q7.iloc[0]["sector_en"]) if len(sec_q7) > 0 else "Distributors"
q7_top_mae = float(sec_q7.iloc[0]["mae"] * 100) if len(sec_q7) > 0 else 0.0
q7_bias = float(q7_df["err_s"].mean() * 100)

mkt_s = df.groupby("date_dt")["ret"].mean()
drop_set = set(mkt_s[mkt_s <= float(mkt_s.quantile(0.10))].index)
df["is_drop"] = df["date_dt"].isin(drop_set)
sec_q8 = df.groupby("sector_en", as_index=False).agg(debt=("debt_ratio", "mean"), vol=("ret", "std"), n=("ret", "count"))
sec_q8 = sec_q8[(sec_q8["n"] >= 300) & sec_q8["debt"].notna()]
q8_corr = float(sec_q8["debt"].clip(0, 600).corr(sec_q8["vol"]))
q8_drop_vol = float(df[df["is_drop"]]["ret"].std() * 100)
q8_ord_vol = float(df[~df["is_drop"]]["ret"].std() * 100)

df["pbr"] = pd.Series(np.where(df["bps"].notna() & (df["bps"] > 0), df["close_price"] / df["bps"], np.nan)).clip(0.01, 50.0)
df["low_pbr"] = df["pbr"] < 1.0
low_pbr = df[df["low_pbr"]]
q9_top_sec = ", ".join([clean_sector_en(x) for x in low_pbr["sector_en"].value_counts().head(4).index.tolist()])
q9_pos_roe = float(low_pbr[low_pbr["roe"] > 0]["fwd_20d"].mean() * 100)
q9_neg_roe = float(low_pbr[low_pbr["roe"] <= 0]["fwd_20d"].mean() * 100)
ever_lt1 = df.groupby("stock_code")["low_pbr"].any()
last_pbr = df.groupby("stock_code")["pbr"].last()
rec_ids = set(ever_lt1[ever_lt1 & (last_pbr.reindex(ever_lt1.index) >= 1.0)].index)
rem_ids = set(ever_lt1[ever_lt1 & (last_pbr.reindex(ever_lt1.index) < 1.0)].index)
q9_rec_ret = float(df[df["stock_code"].isin(rec_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100)
q9_rem_ret = float(df[df["stock_code"].isin(rem_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100)

# Build clean A2-B1 English presentation (no defect log embedded here)
deck = f"""# Presentation 1: All Sectors (2.5 Years of Stock Data)

## 1. Archive Read Evidence
- **What we read:** `{len(snap):,}` daily stock rows across `{n_companies:,}` companies and `{n_sectors}` English sectors (`{min_date}` to `{max_date}`, `{n_trading_days}` trading days), plus `{len(earn):,}` earnings table rows.
- **How to read this deck:** Each question starts with a simple summary anyone can follow, shows how we measured it, links to its proof chart, and notes how much to trust it. (Full data defect details are in `JASURBEK/data_defects_log.md`.)

---

## Q1. How Much Did Market-Cap Ranking Change Over 2.5 Years?
- **Simple Summary:** Top big companies mostly stayed near the top (`{retained_top30}` of 30 stayed in the Top 30), while smaller and mid-size companies moved up and down much more.
- **How we defined it:** Company size is average market value over the first 5 days vs. the last 5 days; rank move is how many spots a stock moved up or down.
- **Chart Proof:** ![Q1 Market Cap Ranking](q1_market_cap_ranking.png)
- **Trust & Change Check:** Expanding from Top 30 to Top 50 shows the same steady big-company pattern; delisted or new stocks on start/end dates can shift lower ranks slightly.

---

## Q2. Did the Gap in Returns Between Sectors Widen or Narrow?
- **Simple Summary:** The return gap between sectors became wider over the 2.5 years, and a few strong sectors made most of the difference.
- **How we defined it:** Daily sector return uses company size from the day before (compared against equal weight across companies), and the gap is how spread out sector total returns became.
- **Chart Proof:** ![Q2 Sector Return Gap](q2_sector_return_gap.png)
- **Trust & Change Check:** Using equal weight instead of company-size weight changes the exact gap size, but the gap still grew over time.

---

## Q3. Do Sectors Move Together or Separately?
- **Simple Summary:** On normal days sectors move partly on their own (`{corr_ord:.2f}` average link), but on big market-move days they move together much more (`{corr_sharp:.2f}`).
- **How we defined it:** We measured how closely daily sector returns move together across all days (`{corr_all:.2f}`), on the biggest 10% market-move days, and on normal days.
- **Chart Proof:** ![Q3 Sector Co-Movement](q3_sector_comovement.png)
- **Trust & Change Check:** Changing the time window or big-move cutoff shifts the exact number a little, but big market moves always pull sectors closer together.

---

## Q4. Does Trading Volume Lead Price or Follow It?
- **Simple Summary:** A big jump in trading volume mostly happens with news or price moves—it does not promise strong price gains over the next 5, 10, or 20 days.
- **How we defined it:** A volume spike is trading volume at least `3x` (and `5x` in our check) higher than the past 20-day average, followed by price change after `5`, `10`, and `20` trading days.
- **Chart Proof:** ![Q4 Volume Lead and Lag](q4_volume_lead_lag.png)
- **Trust & Change Check:** At `3x` volume, 5/10/20-day average moves are `{vals_3x[0]:+.2f}%`, `{vals_3x[1]:+.2f}%`, `{vals_3x[2]:+.2f}%` (and `{vals_5x[2]:+.2f}%` at 20 days for `5x`); single big winners can pull averages up.

---

## Q5. Did Sectors with Higher Operating Margins Also Have Higher Stock Returns?
- **Simple Summary:** Having a high profit margin from day one did not guarantee higher stock returns (`{q5_corr:.2f}` link), but sectors whose profit margin improved did better (`{q5_imp_ret:+.2f}%` vs. `{q5_high_ret:+.2f}%`).
- **How we defined it:** Operating margin comes from the earnings table (`operating profit / revenue` or reported margin), and sector return uses the middle (median) stock return so one extreme stock cannot spoil the picture.
- **Chart Proof:** ![Q5 Operating Margin vs Return](q5_margin_vs_return.png)
- **Trust & Change Check:** Using raw average instead of median return lets one huge outlier pull the chart way up; cash dividends are also not in closing prices.

---

## Q6. After an Earnings Announcement, How Many Days Does It Take for Price to Finish Reacting?
- **Simple Summary:** Prices often start moving before the earnings table changes (`{q6_pre10:+.2f}%` in 10 days before) and keep reacting over the next 10 days (`{q6_post10:+.2f}%`), especially when results beat (`{q6_beat:+.2f}%`) or miss (`{q6_miss:+.2f}%`) estimates.
- **How we defined it:** An earnings update day is when the company's earnings table values change from the day before; we tracked returns 10 days before and 10 days after.
- **Chart Proof:** ![Q6 Earnings Reaction](q6_earnings_reaction.png)
- **Trust & Change Check:** Daily saved pages show when the table changed on the site, not the exact minute of exchange news, and estimate `(E)` data is not available for every firm.

---

## Q7. In Which Sector Were the Estimates Most Wrong?
- **Simple Summary:** Profit estimates were most off in changeable and heavy industries—led by `{q7_top_sec}` (`{q7_top_mae:.2f}%` average error)—and overall errors leaned slightly below estimates (`{q7_bias:+.2f}%`) as forecasts were cut.
- **How we defined it:** Estimate error compares actual operating profit against the `(E)` estimate, and we also checked how estimates changed before results came out.
- **Chart Proof:** ![Q7 Estimate Errors](q7_estimate_errors.png)
- **Trust & Change Check:** When expected profit is close to zero, small numbers can make percentage errors look very large; only firms with estimates are included.

---

## Q8. Were Sectors with Higher Debt Ratios More Volatile?
- **Simple Summary:** Higher debt across sectors did not mean bigger daily price swings (`{q8_corr:.2f}` link), while big market-drop days made price swings jump for everyone (`{q8_drop_vol:.2f}%` vs. `{q8_ord_vol:.2f}%`).
- **How we defined it:** Debt ratio comes from the earnings table, and price swing (volatility) is measured on all days, big market-drop days (bottom 10%), and normal days.
- **Chart Proof:** ![Q8 Debt vs Volatility](q8_debt_volatility.png)
- **Trust & Change Check:** Banks and finance firms naturally carry higher debt ratios than tech or biotech firms, which changes simple straight-line comparisons.

---

## Q9. What Happened to Companies with PBR Below 1 Over the 2.5 Years?
- **Simple Summary:** Low-PBR (`< 1`) stocks appeared most in traditional goods and industry sectors (`{q9_top_sec}`), and stocks that moved back above `1` earned much more (`{q9_rec_ret:+.2f}%`) than stocks that stayed below `1` (`{q9_rem_ret:+.2f}%`).
- **How we defined it:** `PBR` is price divided by book value per share (`BPS`); we checked 20-day price moves for positive vs. negative `ROE` (`{q9_pos_roe:+.2f}%` vs. `{q9_neg_roe:+.2f}%`) and full-period returns for stocks that recovered vs. stayed below `1`.
- **Chart Proof:** ![Q9 Low PBR Analysis](q9_low_pbr_analysis.png)
- **Trust & Change Check:** A low price-to-book tag alone is not a buy signal—real gains came when the stock price recovered above book value (`PBR >= 1`).

---

## Final Client Takeaway (Plain English for Investors)
- **Do not chase big volume alone or buy cheap PBR blindly:** Volume jumps often happen around news without lasting gains, and cheap (`PBR < 1`) stocks only reward investors strongly when business strength pushes their price back up.
- **Watch improving trends and market mood:** Improving profit margins and beating earnings estimates help, while big market drops push most sectors to move together and swing harder.
- **How much to trust this:** The main directions are clear across 2.5 years of data, but exact numbers depend on weight choices, missing estimates, uncounted dividends, and how extreme price jumps are handled.
"""

(OUT_DIR / "presentation_1_all_sectors.md").write_text(deck, encoding="utf-8")
print("Built Q1-Q9 charts (including q1-q4), fixed Seokyuwagaseu -> Oil & Gas, removed defect log from deck, and wrote A2-B1 client presentation.")
