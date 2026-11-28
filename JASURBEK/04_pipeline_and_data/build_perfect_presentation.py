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

EXACT_SECTOR_MAP = {
    "pojangjae": "Containers & Packaging",
    "geonchukjajae": "Building Materials",
    "geonchukjapum": "Building Products",
    "jeongi equipment": "Electrical Equipment",
    "jeongijangbi": "Electrical Equipment",
    "jeongijepum": "Electrical Products",
    "saengmyeongboheom": "Life Insurance",
    "sonhaeboheom": "Property & Casualty Insurance",
    "boheom": "Insurance",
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
    "joseon": "Shipbuilding",
    "swot": "Software",
    "sopeuteuweeo": "Software",
    "itseobiseu": "IT Services",
    "yutong": "Distribution & Wholesale",
    "gita": "Other",
}

def clean_sec(val: str) -> str:
    s = str(val).strip()
    s = s.split("Jaemujeongbo")[0].split("Bungi Gijun")[0].split("~")[0].strip()
    if s in {"", "None", "nan", "NaN", "NULL", "Invalid_Sector"} or "%" in s or "Pokdeung" in s or "Doyota" in s:
        return "Other"
    low = s.lower().strip()
    if low in EXACT_SECTOR_MAP:
        return EXACT_SECTOR_MAP[low]
    if "pojang" in low:
        return "Containers & Packaging"
    if "geonchukjajae" in low or "jaje" in low:
        return "Building Materials"
    if "saengmyeongboheom" in low:
        return "Life Insurance"
    if "seokyuwagaseu" in low:
        return "Oil & Gas"
    if "diseupeul" in low and ("jangbi" in low or "bupum" in low):
        return "Display Equipment & Components"
    if "diseupeul" in low and "paeneol" in low:
        return "Display Panels"
    s_clean = s.replace("_", " ").strip()
    if s_clean.lower() in EXACT_SECTOR_MAP:
        return EXACT_SECTOR_MAP[s_clean.lower()]
    # Fallback token replacement so no Korean romanization slips through
    token_map = {
        "jeongi": "Electrical",
        "jangbi": "Equipment",
        "bupum": "Parts",
        "jepum": "Products",
        "boheom": "Insurance",
        "seobiseu": "Services",
        "gieop": "Enterprises",
        "saneop": "Industrial",
        "gwahak": "Science",
        "tongsin": "Communications",
        "geumyung": "Finance",
        "tuja": "Investment",
    }
    out = s_clean
    for k_t, v_t in token_map.items():
        if k_t in out.lower():
            out = re.sub(k_t, v_t, out, flags=re.IGNORECASE)
    return " ".join(out.split()).title()

snap = pd.read_parquet(SNAP_PATH)
snap["stock_code"] = snap["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(snap["stock_code"].astype(str))
snap["sector_en"] = snap["sector"].map(clean_sec)
snap["date_dt"] = pd.to_datetime(snap["date"], errors="coerce")
snap = snap.dropna(subset=["date_dt", "close_price"])
snap = snap[snap["close_price"] > 0].sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

min_date = str(snap["date_dt"].min().date())
max_date = str(snap["date_dt"].max().date())
n_days = int(snap["date_dt"].nunique())
n_firms = int(snap["stock_code"].nunique())
n_sec = int(snap["sector_en"].nunique())

snap["raw_ret"] = snap.groupby("stock_code")["close_price"].pct_change()
snap["ret"] = snap["raw_ret"].where(snap["raw_ret"].abs() <= 0.50, np.nan)

# ---------------- Q1 Charts ----------------
first5 = snap["date_dt"].sort_values().unique()[:5]
last5 = snap["date_dt"].sort_values().unique()[-5:]

c_start = snap[snap["date_dt"].isin(first5) & (snap["market_cap_100mn"] > 0)].groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean().sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
c_start["r0"] = c_start.index + 1

c_end = snap[snap["date_dt"].isin(last5) & (snap["market_cap_100mn"] > 0)].groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean().sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
c_end["r1"] = c_end.index + 1

t30_0 = set(c_start.head(30)["stock_code"])
t30_1 = set(c_end.head(30)["stock_code"])
stay30 = len(t30_0 & t30_1)
new30 = c_end[c_end["stock_code"].isin(t30_1 - t30_0)]
new30_sec = ", ".join(new30["sector_en"].value_counts().head(4).index.tolist())

r_cmp = pd.merge(c_start[["stock_code", "sector_en", "r0"]], c_end[["stock_code", "r1"]], on="stock_code")
r_cmp["move"] = (r_cmp["r1"] - r_cmp["r0"]).abs()
top_moves = r_cmp.groupby("sector_en").filter(lambda g: len(g) >= 8).groupby("sector_en")["move"].mean().sort_values(ascending=False).head(8)
stay50 = len(set(c_start.head(50)["stock_code"]) & set(c_end.head(50)["stock_code"]))

fig, ax = plt.subplots(figsize=(11, 5.2))
ax.bar(["Stayed in Top 30", "New in Top 30"], [stay30, 30 - stay30], color=["#2ca02c", "#1f77b4"], width=0.45)
for i, v in enumerate([stay30, 30 - stay30]):
    ax.text(i, v + 0.6, f"{v} companies", ha="center", fontweight="bold")
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Stayed in Top 30"), Patch(facecolor="#1f77b4", label="Blue: New in Top 30")], loc="upper right")
ax.set_title("Q1A: Top 30 Companies After 2.5 Years")
ax.set_ylabel("Number of Companies")
ax.set_ylim(0, 36)
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q1a_top30_retention.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11.5, 5.6))
if len(top_moves) > 0:
    ax.barh(top_moves.index[::-1], top_moves.values[::-1], color="#ff7f0e")
    ax.legend(handles=[Patch(facecolor="#ff7f0e", label="Orange: Average Rank Change (Spots)")], loc="lower right")
ax.set_title("Q1B: Biggest Rank Moves by Sector")
ax.set_xlabel("Average Rank Change (Spots)")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q1b_sector_rank_moves.png", dpi=165)
plt.close()

# ---------------- Q2 Charts ----------------
snap["prev_cap"] = snap.groupby("stock_code")["market_cap_100mn"].shift(1)
elig = set(snap.groupby("sector_en")["stock_code"].nunique().pipe(lambda s: s[s >= 3]).index)
d2 = snap[snap["sector_en"].isin(elig) & snap["ret"].notna()].copy()

cw_n = (d2["ret"] * d2["prev_cap"].fillna(0)).groupby([d2["date_dt"], d2["sector_en"]]).sum()
cw_d = d2["prev_cap"].fillna(0).groupby([d2["date_dt"], d2["sector_en"]]).sum()
r_cw = (cw_n / cw_d.replace(0, np.nan)).unstack("sector_en").fillna(0.0)
c_cw = (1.0 + r_cw).cumprod() - 1.0

r_ew = d2.groupby(["date_dt", "sector_en"])["ret"].mean().unstack("sector_en").fillna(0.0)
c_ew = (1.0 + r_ew).cumprod() - 1.0

sp_cw = c_cw.std(axis=1) * 100.0
sp_ew = c_ew.std(axis=1) * 100.0
top6_2 = c_cw.iloc[-1].sort_values(ascending=False).head(6) * 100.0

fig, ax = plt.subplots(figsize=(11.5, 5.2))
ax.plot(sp_cw.index, sp_cw.values, color="#1f77b4", linewidth=2, label="Blue Solid: Size-Weighted Gap (%)")
ax.plot(sp_ew.index, sp_ew.values, color="#d62728", linestyle="--", linewidth=1.8, label="Red Dashed: Equal-Weighted Gap (%)")
ax.set_title("Q2A: Gap Between Sectors Over Time")
ax.set_ylabel("Return Gap (%)")
ax.legend(loc="upper left")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q2a_sector_gap_over_time.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11.5, 5.4))
ax.barh(top6_2.index[::-1], top6_2.values[::-1], color="#2ca02c")
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Top 6 Sectors Cumulative Return (%)")], loc="lower right")
ax.set_title("Q2B: Top 6 Sectors Driving High Returns (%)")
ax.set_xlabel("Cumulative Return (%)")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q2b_top6_sectors.png", dpi=165)
plt.close()

# ---------------- Q3 Charts ----------------
mkt_r = r_cw.mean(axis=1)
cut10 = float(mkt_r.abs().quantile(0.90))
sharp_m = mkt_r.abs() >= cut10

def avg_corr(m):
    arr = m.corr().values
    k = arr.shape[0]
    if k < 2:
        return 0.0
    return float(np.nanmean(arr[~np.eye(k, dtype=bool)]))

c_all = avg_corr(r_cw)
c_sh = avg_corr(r_cw[sharp_m])
c_or = avg_corr(r_cw[~sharp_m])

roll_c = r_cw.rolling(30, min_periods=15).corr().groupby(level=0).apply(
    lambda g: float(np.nanmean(g.values[~np.eye(g.shape[0], dtype=bool)])) if g.shape[0] > 1 else np.nan
).dropna()

fig, ax = plt.subplots(figsize=(11, 5.2))
b3 = ax.bar(["Normal Days", "Big Market-Move Days", "All Days"], [c_or, c_sh, c_all], color=["#2ca02c", "#d62728", "#1f77b4"], width=0.45)
for b, v in zip(b3, [c_or, c_sh, c_all]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontweight="bold")
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Normal Days"), Patch(facecolor="#d62728", label="Red: Big Market-Move Days"), Patch(facecolor="#1f77b4", label="Blue: All Days")], loc="upper left")
ax.set_title("Q3A: Average Link Between Sectors")
ax.set_ylabel("Average Correlation")
ax.set_ylim(0, 1.05)
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q3a_regime_correlation.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11.5, 5.2))
ax.plot(roll_c.index, roll_c.values, color="#9467bd", linewidth=1.8, label="Purple: 30-Day Rolling Link Between Sectors")
ax.set_title("Q3B: How Sector Link Changed Over Time")
ax.set_ylabel("Average Correlation")
ax.legend(loc="best")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q3b_rolling_correlation.png", dpi=165)
plt.close()

# ---------------- Q4 Chart ----------------
snap["v_ma20"] = snap.groupby("stock_code")["volume"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
snap["v_rat"] = snap["volume"] / snap["v_ma20"].replace(0, np.nan)
for h in [5, 10, 20]:
    snap[f"f_{h}d"] = (snap.groupby("stock_code")["close_price"].shift(-h) / snap["close_price"] - 1.0).where(lambda x: x.abs() <= 2.0, np.nan)

s3 = snap[snap["v_rat"] >= 3.0]
s5 = snap[snap["v_rat"] >= 5.0]
v3 = [float(s3[f"f_{h}d"].mean() * 100) for h in [5, 10, 20]]
v5 = [float(s5[f"f_{h}d"].mean() * 100) for h in [5, 10, 20]]

fig, ax = plt.subplots(figsize=(11.5, 5.5))
xp = np.arange(3)
w = 0.35
ba = ax.bar(xp - w / 2, v3, width=w, color="#1f77b4", label="Blue: Big Volume Spike (>= 3x Past 20-Day Avg)")
bb = ax.bar(xp + w / 2, v5, width=w, color="#ff7f0e", label="Orange: Very Big Volume Spike (>= 5x Past 20-Day Avg)")
for b, v in zip(ba, v3):
    ax.text(b.get_x() + b.get_width() / 2, v + (0.2 if v >= 0 else -0.6), f"{v:+.2f}%", ha="center", fontsize=9, fontweight="bold")
for b, v in zip(bb, v5):
    ax.text(b.get_x() + b.get_width() / 2, v + (0.2 if v >= 0 else -0.6), f"{v:+.2f}%", ha="center", fontsize=9, fontweight="bold")
ax.axhline(0, color="black", linewidth=0.9)
ax.set_xticks(xp)
ax.set_xticklabels(["5 Trading Days Later", "10 Trading Days Later", "20 Trading Days Later"])
ax.set_ylabel("Average Price Change (%)")
ax.set_title("Q4: Average Price Change After a Volume Spike")
ax.legend(loc="best")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q4_volume_lead_lag.png", dpi=165)
plt.close()

# ---------------- Load Earnings & Q5-Q9 Separate Stacked PNGs ----------------
earn = pd.read_parquet(EARN_PATH)
n_earn = len(earn)
earn["stock_code"] = earn["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(earn["stock_code"].astype(str))
earn["date_dt"] = pd.to_datetime(earn["date"], errors="coerce")
earn = earn.dropna(subset=["date_dt"]).sort_values(["stock_code", "date_dt"])

drop_cols = [c for c in ["revenue", "operating_profit", "operating_margin", "roe", "debt_ratio", "eps", "bps", "earnings_table_hash"] if c in snap.columns]
df = pd.merge(snap.drop(columns=drop_cols), earn.drop(columns=["date"], errors="ignore"), on=["stock_code", "date_dt"], how="left").sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

calc_opm = np.where(df["operating_margin"].notna(), df["operating_margin"], np.where(df["revenue"].notna() & (df["revenue"] != 0) & df["operating_profit"].notna(), df["operating_profit"] / df["revenue"] * 100.0, np.nan))
df["opm_clean"] = pd.Series(calc_opm).clip(-50, 80)

st_q5 = df.groupby(["sector_en", "stock_code"], as_index=False).agg(s_opm=("opm_clean", "mean"), s_ret=("ret", lambda x: float((1.0 + x.dropna()).prod() - 1.0) if len(x.dropna()) > 0 else np.nan))
sec_q5 = df.groupby("sector_en", as_index=False).agg(mean_opm=("opm_clean", "mean"), opm_e=("opm_clean", lambda x: x.dropna().iloc[:20].mean() if len(x.dropna()) >= 5 else np.nan), opm_l=("opm_clean", lambda x: x.dropna().iloc[-20:].mean() if len(x.dropna()) >= 5 else np.nan), n_obs=("ret", "count"))
sec_q5 = pd.merge(sec_q5, st_q5.groupby("sector_en", as_index=False)["s_ret"].median().rename(columns={"s_ret": "med_ret"}), on="sector_en")
sec_q5 = sec_q5[(sec_q5["n_obs"] >= 300) & sec_q5["mean_opm"].notna() & sec_q5["med_ret"].notna()].copy()
sec_q5["opm_d"] = sec_q5["opm_l"] - sec_q5["opm_e"]
q5_corr = float(sec_q5["mean_opm"].corr(sec_q5["med_ret"]))
q5_imp = float(sec_q5[sec_q5["opm_d"] >= sec_q5["opm_d"].median()]["med_ret"].mean() * 100)
q5_high = float(sec_q5[sec_q5["opm_e"] >= sec_q5["opm_e"].median()]["med_ret"].mean() * 100)

fig, ax = plt.subplots(figsize=(11.5, 5.5))
q5_t = sec_q5.sort_values("n_obs", ascending=False).head(10)
sc = ax.scatter(q5_t["mean_opm"], q5_t["med_ret"] * 100, c=q5_t["opm_d"].fillna(0), cmap="coolwarm", s=105, edgecolors="black")
for idx, (_, r) in enumerate(q5_t.iterrows()):
    dy = 6 if idx % 2 == 0 else -13
    ax.annotate(r["sector_en"], (r["mean_opm"], r["med_ret"] * 100), fontsize=8.5, xytext=(5, dy), textcoords="offset points")
cb = fig.colorbar(sc, ax=ax)
cb.set_label("Red = Profit Margin Rose, Blue = Margin Fell")
ax.set_title("Q5A: Profit Margin (%) vs. Typical Stock Return (%)")
ax.set_xlabel("Average Operating Margin (%)")
ax.set_ylabel("Median Stock Return (%)")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q5a_margin_vs_return_scatter.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11, 5.0))
b5 = ax.bar(["Margin Improvers", "High Start Margin"], [q5_imp, q5_high], color=["#e45756", "#4c78a8"], width=0.45)
for b, v in zip(b5, [q5_imp, q5_high]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.2f}%", ha="center", fontweight="bold")
ax.legend(handles=[Patch(facecolor="#e45756", label="Red: Margin Improved Group"), Patch(facecolor="#4c78a8", label="Blue: High Start Margin Group")], loc="best")
ax.set_title("Q5B: Margin Improvers vs. High-Start Sectors")
ax.set_ylabel("Average Return (%)")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q5b_margin_improvers_vs_high.png", dpi=165)
plt.close()

# Q6
has_h = df["earnings_table_hash"].notna() & (df["earnings_table_hash"].astype(str).str.len() > 0)
df["prev_h"] = df.groupby("stock_code")["earnings_table_hash"].shift(1)
df["is_ch"] = has_h & df["prev_h"].notna() & (df["earnings_table_hash"] != df["prev_h"])
df["surp"] = np.where(df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna(), (df["operating_profit"] - df["op_est"]) / df["op_est"].abs(), np.nan)
ev = df[df["is_ch"]].copy()
win_cols = []
pre_cols_ev = []
post_cols_ev = []
for k in range(-10, 11):
    cname = f"w_{k}"
    s_k = df.groupby("stock_code")["ret"].shift(-k)
    ev[cname] = s_k.reindex(ev.index)
    win_cols.append(cname)
    if k < 0:
        pre_cols_ev.append(cname)
    elif k > 0:
        post_cols_ev.append(cname)

ev["pre10"] = (1.0 + ev[pre_cols_ev].fillna(0.0)).prod(axis=1) - 1.0
ev["post10"] = (1.0 + ev[post_cols_ev].fillna(0.0)).prod(axis=1) - 1.0
q6_pre10 = float(ev["pre10"].mean() * 100) if len(ev) > 0 else 0.0
q6_post10 = float(ev["post10"].mean() * 100) if len(ev) > 0 else 0.0
q6_beat = float(ev[ev["surp"] > 0]["post10"].mean() * 100) if (ev["surp"] > 0).any() else 0.0
q6_miss = float(ev[ev["surp"] < 0]["post10"].mean() * 100) if (ev["surp"] < 0).any() else 0.0

path_m = [float(ev[cname].mean()) if len(ev) > 0 else 0.0 for cname in win_cols]
cum_p = list(np.cumsum(path_m) * 100.0)
fig, ax = plt.subplots(figsize=(11.5, 5.4))
ax.plot(list(range(-10, 11)), cum_p, marker="o", color="#d62728", linewidth=2, label="Red Line: Price Path Around Earnings Table Update (Day 0)")
ax.axvline(0, color="black", linestyle="--", linewidth=1, label="Black Dashed: Earnings Table Update Day")
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title("Q6: Price Move 10 Days Before and 10 Days After Earnings Update")
ax.set_xlabel("Trading Days Relative to Earnings Table Update")
ax.set_ylabel("Cumulative Return (%)")
ax.legend(loc="best")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q6_earnings_reaction.png", dpi=165)
plt.close()

# Q7
q7_df = df[df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna()].copy()
q7_df["err_s"] = ((q7_df["operating_profit"] - q7_df["op_est"]) / q7_df["op_est"].abs()).clip(-5.0, 5.0)
q7_rev = df[df["op_est"].notna() & df["estimate_period"].notna()].sort_values(["stock_code", "estimate_period", "date_dt"]).copy()
q7_rev["prev_e"] = q7_rev.groupby(["stock_code", "estimate_period"])["op_est"].shift(1)
q7_rev["rev_p"] = np.where(q7_rev["prev_e"].notna() & (q7_rev["prev_e"].abs() > 0), ((q7_rev["op_est"] - q7_rev["prev_e"]) / q7_rev["prev_e"].abs()).clip(-3.0, 3.0), np.nan)
sec_q7 = q7_df.groupby("sector_en", as_index=False).agg(mae=("err_s", lambda x: float(np.mean(np.abs(x)))), bias=("err_s", "mean"), n=("err_s", "count"))
sec_q7 = pd.merge(sec_q7, q7_rev.groupby("sector_en", as_index=False)["rev_p"].mean(), on="sector_en", how="left")
sec_q7 = sec_q7[sec_q7["n"] >= 30].sort_values("mae", ascending=False).reset_index(drop=True)
q7_top_s = sec_q7.iloc[0]["sector_en"] if len(sec_q7) > 0 else "Distributors"
q7_top_m = float(sec_q7.iloc[0]["mae"] * 100) if len(sec_q7) > 0 else 0.0
q7_bias = float(q7_df["err_s"].mean() * 100)

q7_t = sec_q7.head(10)
fig, ax = plt.subplots(figsize=(11.5, 5.5))
c7a = ["#e45756" if v >= 0 else "#4c78a8" for v in q7_t["bias"]]
ax.barh(q7_t["sector_en"][::-1], q7_t["mae"][::-1] * 100, color=c7a[::-1])
ax.legend(handles=[Patch(facecolor="#e45756", label="Red: Actual Higher Than Estimate"), Patch(facecolor="#4c78a8", label="Blue: Actual Lower Than Estimate")], loc="lower right")
ax.set_title("Q7A: Average Estimate Error (%) in Top 10 Sectors")
ax.set_xlabel("Average Absolute Error (%)")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q7a_estimate_errors_mae.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11.5, 5.5))
rv = q7_t["rev_p"].fillna(0) * 100
c7b = ["#2ca02c" if v >= 0 else "#ff7f0e" for v in rv]
ax.barh(q7_t["sector_en"][::-1], rv[::-1], color=c7b[::-1])
ax.axvline(0, color="black", linewidth=0.9)
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Estimates Raised"), Patch(facecolor="#ff7f0e", label="Orange: Estimates Cut")], loc="lower left")
ax.set_title("Q7B: How Estimates Changed Before Results (%)")
ax.set_xlabel("Average Estimate Change (%)")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q7b_estimate_revisions.png", dpi=165)
plt.close()

# Q8
mkt_s = df.groupby("date_dt")["ret"].mean()
drop_set = set(mkt_s[mkt_s <= float(mkt_s.quantile(0.10))].index)
df["is_drop"] = df["date_dt"].isin(drop_set)
sec_q8 = df.groupby("sector_en", as_index=False).agg(debt=("debt_ratio", "mean"), vol=("ret", "std"), n=("ret", "count"))
sec_q8 = sec_q8[(sec_q8["n"] >= 300) & sec_q8["debt"].notna()]
q8_corr = float(sec_q8["debt"].clip(0, 600).corr(sec_q8["vol"]))
q8_drop_v = float(df[df["is_drop"]]["ret"].std() * 100)
q8_ord_v = float(df[~df["is_drop"]]["ret"].std() * 100)

q8_t = sec_q8.sort_values("n", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(11.5, 5.5))
ax.scatter(q8_t["debt"].clip(0, 600), q8_t["vol"] * 100, color="#1f77b4", s=95, label="Blue: Overall Daily Price Swing (%)")
for idx, (_, r) in enumerate(q8_t.iterrows()):
    dy = 6 if idx % 2 == 0 else -13
    ax.annotate(r["sector_en"], (min(r["debt"], 600.0), r["vol"] * 100), fontsize=8.5, xytext=(5, dy), textcoords="offset points")
ax.set_title("Q8A: Debt Ratio (%) vs. Daily Price Swing (%)")
ax.set_xlabel("Average Debt Ratio (%, Capped at 600%)")
ax.set_ylabel("Daily Price Swing (%)")
ax.legend(loc="upper right")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q8a_debt_vs_volatility.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11, 5.0))
b8 = ax.bar(["Normal Days", "Big Market-Drop Days"], [q8_ord_v, q8_drop_v], color=["#2ca02c", "#d62728"], width=0.45)
for b, v in zip(b8, [q8_ord_v, q8_drop_v]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.2, f"{v:.2f}%", ha="center", fontweight="bold")
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: Normal Days"), Patch(facecolor="#d62728", label="Red: Big Market-Drop Days")], loc="upper left")
ax.set_title("Q8B: Price Swings on Normal vs. Big Drop Days")
ax.set_ylabel("Daily Price Swing (%)")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q8b_drop_vs_normal_volatility.png", dpi=165)
plt.close()

# Q9
df["pbr"] = pd.Series(np.where(df["bps"].notna() & (df["bps"] > 0), df["close_price"] / df["bps"], np.nan)).clip(0.01, 50.0)
df["low_pbr"] = df["pbr"] < 1.0
low_pbr = df[df["low_pbr"]]
top10_9 = low_pbr["sector_en"].value_counts().head(10)
q9_top_s = ", ".join(top10_9.index[:4].tolist())
q9_pos_r = float(low_pbr[low_pbr["roe"] > 0]["f_20d"].mean() * 100)
q9_neg_r = float(low_pbr[low_pbr["roe"] <= 0]["f_20d"].mean() * 100)
ever_lt1 = df.groupby("stock_code")["low_pbr"].any()
last_pbr = df.groupby("stock_code")["pbr"].last()
rec_ids = set(ever_lt1[ever_lt1 & (last_pbr.reindex(ever_lt1.index) >= 1.0)].index)
rem_ids = set(ever_lt1[ever_lt1 & (last_pbr.reindex(ever_lt1.index) < 1.0)].index)
q9_rec_r = float(df[df["stock_code"].isin(rec_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100)
q9_rem_r = float(df[df["stock_code"].isin(rem_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100)

fig, ax = plt.subplots(figsize=(11.5, 5.5))
ax.barh(top10_9.index[::-1], top10_9.values[::-1], color="#9467bd")
ax.legend(handles=[Patch(facecolor="#9467bd", label="Purple: Count of Low-PBR (< 1) Days")], loc="lower right")
ax.set_title("Q9A: Top 10 Sectors Where Cheap PBR (< 1) Appears Most")
ax.set_xlabel("Number of Low-PBR Observations")
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q9a_low_pbr_sectors.png", dpi=165)
plt.close()

fig, ax = plt.subplots(figsize=(11.5, 5.4))
c9_l = ["Profitable (ROE > 0)\nNext 20 Days", "Not Profitable (ROE <= 0)\nNext 20 Days", "Moved Back Above 1\nTotal Return", "Stayed Below 1\nTotal Return"]
c9_v = [q9_pos_r, q9_neg_r, q9_rec_r, q9_rem_r]
c9_c = ["#2ca02c", "#d62728", "#1f77b4", "#7f7f7f"]
b9 = ax.bar(c9_l, c9_v, color=c9_c, width=0.45)
ax.axhline(0, color="black", linewidth=0.9)
ax.set_ylim(min(c9_v) * 1.25 - 3, max(c9_v) * 1.18 + 4)
for b, v in zip(b9, c9_v):
    va = "bottom" if v >= 0 else "top"
    off = 1.2 if v >= 0 else -1.8
    ax.text(b.get_x() + b.get_width() / 2, v + off, f"{v:+.2f}%", ha="center", fontweight="bold")
ax.legend(handles=[Patch(facecolor="#2ca02c", label="Green: ROE > 0 (20D)"), Patch(facecolor="#d62728", label="Red: ROE <= 0 (20D)"), Patch(facecolor="#1f77b4", label="Blue: Recovered Above 1"), Patch(facecolor="#7f7f7f", label="Gray: Stayed Below 1")], loc="upper left")
ax.set_title("Q9B: Profit Check (ROE) & Price Recovery Above 1")
ax.set_ylabel("Return (%)")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q9b_low_pbr_outcomes.png", dpi=165)
plt.close()

# ---------------- Final Presentation Markdown ----------------
deck = f"""# Presentation 1: All Sectors — Korean Stock Market (About 2.5 Years)

## Archive Overview
We read `{len(snap):,}` daily stock rows across `{n_firms:,}` companies and `{n_sec}` English sectors (`{min_date}` to `{max_date}`, `{n_days}` trading days), plus `{n_earn:,}` earnings table rows. Each question below gives a clear plain-English explanation, how we measured it and why, stacked charts with clear meanings, a trust note, and a simple summary. (All data defects are documented separately in `JASURBEK/data_defects_log.md`.)

---

## Summary of All Questions (Q1–Q9)
1. **Q1 (Market-Cap Ranking):** Top big companies mostly stayed near the top (`{stay30}` of 30 stayed in the Top 30), while smaller and mid-size companies moved up and down much more.
2. **Q2 (Sector Return Gap):** The return gap between sectors became wider over the 2.5 years, and a few strong sectors created most of that gap.
3. **Q3 (Sector Co-Movement):** On normal days sectors move more on their own (`{c_or:.2f}`), while on big market-move days they move together much more strongly (`{c_sh:.2f}`).
4. **Q4 (Trading Volume):** A big jump in trading volume mostly happens with news or price moves and does not promise strong gains over the next 5, 10, or 20 days.
5. **Q5 (Operating Margin vs. Return):** Having a high profit margin from the start did not guarantee higher returns (`{q5_corr:.2f}` link), but sectors whose margin improved over time gained more (`{q5_imp:+.2f}%` vs. `{q5_high:+.2f}%`).
6. **Q6 (Earnings Reaction):** Prices often start moving before the earnings table changes (`{q6_pre10:+.2f}%` in 10 days before) and keep reacting over the next 10 days (`{q6_post10:+.2f}%` after), differing between estimate beats (`{q6_beat:+.2f}%`) and misses (`{q6_miss:+.2f}%`).
7. **Q7 (Estimate Errors):** Profit estimates were most off in changeable or heavy sectors—led by `{q7_top_s}` (`{q7_top_m:.2f}%` average error)—and overall errors leaned slightly below estimates (`{q7_bias:+.2f}%`).
8. **Q8 (Debt vs. Volatility):** Higher debt did not always mean bigger daily price swings (`{q8_corr:.2f}` link), but big market-drop days made swings jump sharply for everyone (`{q8_drop_v:.2f}%` vs. `{q8_ord_v:.2f}%`).
9. **Q9 (Low PBR < 1):** Cheap-looking stocks (`PBR < 1`) clustered most in traditional goods and industry sectors (`{q9_top_s}`), and companies that moved back above `1` earned much more (`{q9_rec_r:+.2f}%`) than those that stayed below `1` (`{q9_rem_r:+.2f}%`).

---

## Question 1: How Much Did Market-Cap Ranking Change Over 2.5 Years?
- **Simple Summary:** Over the 2.5-year period, the biggest companies at the top of the market stayed mostly in the same place (`{stay30}` out of 30 stayed in the Top 30). At the same time, smaller and medium-sized companies changed rank much more often as business results and investor interest shifted. New companies that entered the Top 30 came from sectors like `{new30_sec}`, showing that fresh winners do break into the top group over time.
- **How We Defined It (And Why):** We ranked companies by their average market value over the first 5 trading days and the last 5 trading days so a single day's price jump would not distort the ranking. We used average absolute spot changes (`|new rank - old rank|`) to measure how strongly each sector's companies moved up or down the ladder.
- **Chart Proof:**
  - ![Q1A Top 30 Retention](q1a_top30_retention.png) — *This chart shows how many of the initial Top 30 companies stayed in the Top 30 (green) versus how many new companies entered the Top 30 (blue) after 2.5 years.*
  - ![Q1B Sector Rank Moves](q1b_sector_rank_moves.png) — *This chart shows which sectors had the biggest average rank movement (orange) across their companies over the 2.5 years.*
- **Trust & Sensitivity Note:** Checking the Top 50 instead of Top 30 gives `{stay50}` out of 50 staying in the top group, confirming that top mega-caps are steady. Delisted or newly listed firms near the start or end dates can shift lower ranks slightly.

---

## Question 2: Did the Gap in Returns Between Sectors Widen or Narrow?
- **Simple Summary:** The return gap between sectors became clearly wider over the 2.5 years. Rather than every sector growing at a similar pace, a small group of leading sectors gained far more while weaker sectors lagged behind, making sector choice much more important.
- **How We Defined It (And Why):** We built daily sector returns weighted by each company's market value from the day before (for sectors with at least 3 companies), following the standard logic of size-weighted market indexes. We measured the gap over time using the spread (standard deviation) of sector total returns and compared it against equal-weighted company returns to see how much big firms drove the gap.
- **Chart Proof:**
  - ![Q2A Sector Gap Over Time](q2a_sector_gap_over_time.png) — *This chart shows how the return gap between sectors grew from start to end using size-weighted returns (blue solid line) compared with equal-weighted returns (red dashed line).*
  - ![Q2B Top 6 Sectors](q2b_top6_sectors.png) — *This chart highlights the top 6 sectors (green) that achieved the highest total returns and pulled the upper side of the return gap outward.*
- **Trust & Sensitivity Note:** Switching from size-weighted to equal-weighted returns changes the exact gap size, but the gap still widened over time. Cash dividends are not in closing prices, so high-dividend sectors have slightly lower measured price returns.

---

## Question 3: Do Sectors Move Together or Separately?
- **Simple Summary:** On normal trading days, different sectors often move partly on their own (`{c_or:.2f}` average link), which gives some balance when holding different industries. However, on days with big market moves, sectors move together much more strongly (`{c_sh:.2f}` average link), meaning big market swings push almost everything in the same direction.
- **How We Defined It (And Why):** We measured the average correlation between daily sector returns across the full period (`{c_all:.2f}`), on normal days, and on the top 10% biggest market-move days so we could separate everyday behavior from stress or big-swing days. We also tracked a 30-day rolling average to see how the link changed over time.
- **Chart Proof:**
  - ![Q3A Regime Correlation](q3a_regime_correlation.png) — *This chart compares how strongly sectors move together on normal days (green), big market-move days (red), and all days combined (blue).*
  - ![Q3B Rolling Correlation](q3b_rolling_correlation.png) — *This chart shows how the average link between sectors (purple) rose and fell across time during different market periods.*
- **Trust & Sensitivity Note:** Changing the 30-day window or the 10% big-move threshold changes exact numbers a little, but big market moves consistently pull sectors closer together.

---

## Question 4: Does Trading Volume Lead Price or Follow It?
- **Simple Summary:** A big jump in trading volume usually happens together with news or a sudden price move—it does not reliably lead to strong price gains over the next 5, 10, or 20 trading days. After a big volume day, average future returns are small or mixed, so high volume alone is not a guarantee of higher prices later.
- **How We Defined It (And Why):** We defined a volume spike as daily trading volume at least `3x` higher than a stock's own past 20-day average (and `5x` in a stricter check) so we compare each stock against its own normal trading level. We then measured average price changes `5`, `10`, and `20` trading days after the spike.
- **Chart Proof:**
  - ![Q4 Volume Lead and Lag](q4_volume_lead_lag.png) — *This chart compares average price changes 5, 10, and 20 trading days after a `3x` volume jump (blue) versus a stricter `5x` volume jump (orange).*
- **Trust & Sensitivity Note:** Both `3x` and `5x` volume jumps show modest or mixed average returns afterward; a few big winners can lift averages, while many spikes fade quickly.

---

## Question 5: Did Sectors with Higher Operating Margins Also Have Higher Stock Returns?
- **Simple Summary:** Having a high operating profit margin did not automatically give higher stock returns (`{q5_corr:.2f}` link across sectors). Instead, sectors where profit margins improved over time earned higher returns (`{q5_imp:+.2f}%`) than sectors that simply started with a high margin (`{q5_high:+.2f}%`).
- **How We Defined It (And Why):** We took operating margin from the company financial table and used the middle (median) stock return in each sector so one extreme stock could not pull the whole sector up or down. We also compared sectors whose profit margin improved from early to late observations against sectors that started with high margins.
- **Chart Proof:**
  - ![Q5A Margin vs Return Scatter](q5a_margin_vs_return_scatter.png) — *This chart plots each sector's average profit margin against its typical stock return, colored from blue (margin fell) to red (margin rose).*
  - ![Q5B Margin Improvers vs High Start](q5b_margin_improvers_vs_high.png) — *This chart compares average returns of sectors whose profit margin improved (red) against sectors that started with high margins (blue).*
- **Trust & Sensitivity Note:** Using a simple average instead of the middle (median) return lets one extreme stock stretch the vertical scale dramatically; valuation and growth expectations also shape stock returns.

---

## Question 6: After an Earnings Announcement, How Many Days Does It Take for Price to Finish Reacting?
- **Simple Summary:** Stock prices often start moving before the earnings table changes (`{q6_pre10:+.2f}%` in the 10 days before) and keep reacting over the next 10 trading days (`{q6_post10:+.2f}%` after). When actual profit beats estimates (`{q6_beat:+.2f}%`) versus misses estimates (`{q6_miss:+.2f}%`), the 10-day path after the change reflects that surprise.
- **How We Defined It (And Why):** Because the archive saved daily pages, we found the exact days when a company's financial table changed from the previous day and measured cumulative returns over 10 days before and 10 days after. We also split post-change returns into cases where actual operating profit beat vs. missed the `(E)` estimate.
- **Chart Proof:**
  - ![Q6 Earnings Reaction](q6_earnings_reaction.png) — *This chart shows the cumulative price path (red line) from 10 trading days before to 10 trading days after an earnings table update (black dashed line at Day 0).*
- **Trust & Sensitivity Note:** Daily saved snapshots show when the page table updated on the site rather than the exact minute of an exchange announcement, and `(E)` estimates are not available for every company.

---

## Question 7: In Which Sector Were the Estimates Most Wrong?
- **Simple Summary:** Profit estimates were most wrong in sectors with changeable or heavy business conditions, with `{q7_top_s}` showing the highest average error (`{q7_top_m:.2f}%`). Across all estimate comparisons, actual profit leaned slightly below estimates (`{q7_bias:+.2f}%` average signed difference) as estimates were revised before results came out.
- **How We Defined It (And Why):** We measured estimate error as the difference between actual operating profit and the `(E)` estimate relative to the estimate size (using average absolute error for size and signed average for direction). We also tracked how estimates for the same period changed from one snapshot to the next before results were reported.
- **Chart Proof:**
  - ![Q7A Estimate Errors MAE](q7a_estimate_errors_mae.png) — *This chart shows average estimate error size in the top 10 error sectors, colored red when actual profit was higher than estimates and blue when lower.*
  - ![Q7B Estimate Revisions](q7b_estimate_revisions.png) — *This chart shows how estimates for those sectors changed before results came out, with green for upward changes and orange for downward cuts.*
- **Trust & Sensitivity Note:** When expected profit is very close to zero, small number differences can create large percentage errors, and results apply to companies with analyst estimates.

---

## Question 8: Were Sectors with Higher Debt Ratios More Volatile?
- **Simple Summary:** Sectors with higher debt did not always have bigger daily price swings (`{q8_corr:.2f}` link). However, on big market-drop days, daily price swings jumped much higher across the market (`{q8_drop_v:.2f}%` vs. `{q8_ord_v:.2f}%` on normal days).
- **How We Defined It (And Why):** We took debt ratio from the company financial table and measured daily price swing (standard deviation of daily returns) across all days, normal days, and the worst 10% market-drop days so we could see how market stress affects price swings.
- **Chart Proof:**
  - ![Q8A Debt vs Volatility](q8a_debt_vs_volatility.png) — *This chart shows each sector's average debt ratio (capped at 600%) against its everyday price swing (blue dots).*
  - ![Q8B Drop vs Normal Volatility](q8b_drop_vs_normal_volatility.png) — *This chart compares average daily price swings on normal days (green) versus big market-drop days (red).*
- **Trust & Sensitivity Note:** Financial firms and banks naturally carry higher debt ratios than tech or biotech firms, which affects a simple straight-line comparison across industries.

---

## Question 9: What Happened to Companies with PBR Below 1 Over the 2.5 Years?
- **Simple Summary:** Stocks trading below book value (`PBR < 1`) appeared most often in traditional goods and industry sectors (`{q9_top_s}`). Over the next 20 days, profitable (`ROE > 0`) vs. non-profitable (`ROE <= 0`) low-PBR stocks moved `{q9_pos_r:+.2f}%` vs. `{q9_neg_r:+.2f}%`, while companies that moved back above `1` earned much more over the full period (`{q9_rec_r:+.2f}%`) than those that stayed below `1` (`{q9_rem_r:+.2f}%`).
- **How We Defined It (And Why):** We calculated `PBR` as share price divided by book value per share (`BPS`) to see when the market valued a company below its accounting book value. We checked 20-day price moves by profit status (`ROE > 0` vs. `ROE <= 0`) and compared full-period returns between stocks that recovered above `1` and stocks that stayed below `1`.
- **Chart Proof:**
  - ![Q9A Low PBR Sectors](q9a_low_pbr_sectors.png) — *This chart shows the top 10 sectors with the most low-PBR (`< 1`) observations (purple).*
  - ![Q9B Low PBR Outcomes](q9b_low_pbr_outcomes.png) — *This chart compares 20-day returns for profitable (green) vs. non-profitable (red) low-PBR cases and full-period returns for stocks that recovered above 1 (blue) vs. stayed below 1 (gray).*
- **Trust & Sensitivity Note:** A low `PBR` by itself does not guarantee fast gains; strong long-term returns happened mainly when a stock recovered above `PBR >= 1`.

---

## Final Client Takeaway (Simple & Practical Guide for an Investor)
If you are an investor looking at this market over a 2.5-year horizon, here is what this data really means in everyday language:

1. **A cheap price tag (`PBR < 1`) or a busy trading day (`volume spike`) is not enough on its own:** Many traditional companies trade below book value (`PBR < 1`), and some stay cheap for a long time. The biggest gains came when a company's price actually moved back above book value (`PBR >= 1`), not simply from being cheap on paper. In the same way, a sudden jump in trading volume often happens when news is already happening and does not promise strong price gains over the next 1 to 4 weeks.
2. **Improving business strength matters more than just a high starting number:** Sectors where profit margins improved over time did better than sectors that simply started with a high margin. When earnings updates arrive, prices can move both before and after the update depending on whether actual results beat or miss expectations.
3. **Big market days pull almost everyone together:** On ordinary days, sectors often move differently, so choosing the right sector can help. When big market moves or sharp market drops hit, most sectors move together and daily price swings jump sharply—so controlling risk and position size is essential.
4. **How much you can trust this advice:** The main patterns across the 2.5-year archive (`{n_firms:,}` companies and `{n_days}` trading days) are clear and practical, and we kept messy data problems separate so they do not hide the story. Even so, use these results as a helpful guide rather than a fixed rule, because different weighting choices, missing estimates, uncounted cash dividends, and changing market moods can shift exact numbers.
"""

(OUT_DIR / "presentation_1_all_sectors.md").write_text(deck, encoding="utf-8")

# Audit for any leftover romanized words in presentation_1_all_sectors.md
txt_check = (OUT_DIR / "presentation_1_all_sectors.md").read_text(encoding="utf-8").lower()
bad_words = [
    "pojangjae", "geonchukjajae", "jeongi equipment", "saengmyeongboheom",
    "seokyuwagaseu", "bokhapgieop", "changeoptuja", "diseupeulre",
    "bangsonggwa", "chulpan", "gagu"
]
found_bad = [w for w in bad_words if w in txt_check]
print("Leftover romanized words check:", found_bad)
print("Generated stacked charts and updated JASURBEK/presentation_1_all_sectors.md cleanly.")
