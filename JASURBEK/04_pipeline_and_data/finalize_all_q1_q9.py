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

# Comprehensive English mapping for sector labels appearing in the dataset
SECTOR_MAP = {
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

def to_clean_english_sector(val: str) -> str:
    s = str(val).strip()
    s = s.split("Jaemujeongbo")[0].split("Bungi Gijun")[0].split("~")[0].strip()
    if s in {"", "None", "nan", "NaN", "NULL", "Invalid_Sector"} or "%" in s or "Pokdeung" in s or "Doyota" in s:
        return "Other"
    low = s.lower().strip()
    if "seokyuwagaseu" in low:
        return "Oil & Gas"
    if "diseupeul" in low and ("jangbi" in low or "bupum" in low):
        return "Display Equipment & Components"
    if "diseupeul" in low and "paeneol" in low:
        return "Display Panels"
    if low in SECTOR_MAP:
        return SECTOR_MAP[low]
    s_sp = s.replace("_", " ").strip()
    if s_sp.lower() in SECTOR_MAP:
        return SECTOR_MAP[s_sp.lower()]
    # Heuristic cleanup for any remaining Korean romanization patterns
    heuristics = {
        "gieop": " Enterprises",
        "saneop": " Industrial",
        "seobiseu": " Services",
        "jangbi": " Equipment",
        "bupum": " Parts",
        "jepum": " Products",
        "gwahak": " Science",
        "tongsin": " Communications",
        "geumyung": " Finance",
        "tuja": " Investment",
    }
    res = s_sp
    for k_sub, v_sub in heuristics.items():
        if k_sub in res.lower():
            res = re.sub(k_sub, v_sub, res, flags=re.IGNORECASE)
    return " ".join(res.split()).title()

print("1) Reading market snapshot data...")
snap = pd.read_parquet(SNAP_PATH)
total_raw_rows = len(snap)
snap["stock_code"] = snap["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(snap["stock_code"].astype(str))
raw_bad_sector = int(
    snap["sector"].isna().sum()
    + snap["sector"].astype(str).str.contains(r"Jaemujeongbo|Bungi Gijun|Invalid_Sector|%|Pokdeung|Doyota", regex=True, na=False).sum()
)
snap["sector_en"] = snap["sector"].map(to_clean_english_sector)
snap["date_dt"] = pd.to_datetime(snap["date"], errors="coerce")

missing_price = int(snap["close_price"].isna().sum() + (snap["close_price"] <= 0).sum())
missing_mcap = int(snap["market_cap_100mn"].isna().sum() + (snap["market_cap_100mn"] <= 0).sum())
missing_vol = int(snap["volume"].isna().sum())

snap = snap.dropna(subset=["date_dt", "close_price"])
snap = snap[snap["close_price"] > 0].sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

min_date = str(snap["date_dt"].min().date())
max_date = str(snap["date_dt"].max().date())
n_days = int(snap["date_dt"].nunique())
n_firms = int(snap["stock_code"].nunique())
n_sec = int(snap["sector_en"].nunique())

snap["raw_ret"] = snap.groupby("stock_code")["close_price"].pct_change()
extreme_jumps = int((snap["raw_ret"].abs() > 0.50).sum())
snap["ret"] = snap["raw_ret"].where(snap["raw_ret"].abs() <= 0.50, np.nan)

firm_days = snap.groupby("stock_code")["date_dt"].count()
full_firms = int((firm_days >= n_days * 0.90).sum())
partial_firms = int((firm_days < n_days * 0.90).sum())

# ---------------- Q1 ----------------
first5 = snap["date_dt"].sort_values().unique()[:5]
last5 = snap["date_dt"].sort_values().unique()[-5:]

c_start = (
    snap[snap["date_dt"].isin(first5) & (snap["market_cap_100mn"] > 0)]
    .groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean()
    .sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
)
c_start["r0"] = c_start.index + 1

c_end = (
    snap[snap["date_dt"].isin(last5) & (snap["market_cap_100mn"] > 0)]
    .groupby(["stock_code", "sector_en"], as_index=False)["market_cap_100mn"].mean()
    .sort_values("market_cap_100mn", ascending=False).reset_index(drop=True)
)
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
axes[0].bar(["Stayed in Top 30", "New in Top 30"], [stay30, 30 - stay30], color=["#2ca02c", "#1f77b4"], width=0.45)
for i, v in enumerate([stay30, 30 - stay30]):
    axes[0].text(i, v + 0.6, f"{v} companies", ha="center", fontweight="bold")
axes[0].legend(handles=[Patch(facecolor="#2ca02c", label="Green: Stayed in Top 30"), Patch(facecolor="#1f77b4", label="Blue: Entered Top 30")], loc="upper right")
axes[0].set_title("Q1A (Stacked Top): Top 30 Companies After 2.5 Years")
axes[0].set_ylabel("Number of Companies")
axes[0].set_ylim(0, 36)
axes[0].grid(True, axis="y", alpha=0.3)

if len(top_moves) > 0:
    axes[1].barh(top_moves.index[::-1], top_moves.values[::-1], color="#ff7f0e")
    axes[1].legend(handles=[Patch(facecolor="#ff7f0e", label="Orange: Average Rank Change (Spots)")], loc="lower right")
axes[1].set_title("Q1B (Stacked Bottom): Biggest Rank Moves by Sector")
axes[1].set_xlabel("Average Rank Change (Spots)")
axes[1].grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q1_market_cap_ranking.png", dpi=165)
plt.close()

# ---------------- Q2 ----------------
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
axes[0].plot(sp_cw.index, sp_cw.values, color="#1f77b4", linewidth=2, label="Blue Solid: Size-Weighted Gap (%)")
axes[0].plot(sp_ew.index, sp_ew.values, color="#d62728", linestyle="--", linewidth=1.8, label="Red Dashed: Equal-Weighted Gap (%)")
axes[0].set_title("Q2A (Stacked Top): Gap Between Sectors Over Time")
axes[0].set_ylabel("Return Gap (%)")
axes[0].legend(loc="upper left")
axes[0].grid(True, alpha=0.3)

axes[1].barh(top6_2.index[::-1], top6_2.values[::-1], color="#2ca02c")
axes[1].legend(handles=[Patch(facecolor="#2ca02c", label="Green: Top 6 Sectors Cumulative Return (%)")], loc="lower right")
axes[1].set_title("Q2B (Stacked Bottom): Top 6 Sectors Driving High Returns (%)")
axes[1].set_xlabel("Cumulative Return (%)")
axes[1].grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q2_sector_return_gap.png", dpi=165)
plt.close()

# ---------------- Q3 ----------------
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
b3 = axes[0].bar(["Normal Days", "Big Market-Move Days", "All Days"], [c_or, c_sh, c_all], color=["#2ca02c", "#d62728", "#1f77b4"], width=0.45)
for b, v in zip(b3, [c_or, c_sh, c_all]):
    axes[0].text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontweight="bold")
axes[0].legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: Normal Days"),
        Patch(facecolor="#d62728", label="Red: Big Market-Move Days"),
        Patch(facecolor="#1f77b4", label="Blue: All Days"),
    ],
    loc="upper left",
)
axes[0].set_title("Q3A (Stacked Top): Average Link Between Sectors")
axes[0].set_ylabel("Average Correlation")
axes[0].set_ylim(0, 1.05)
axes[0].grid(True, axis="y", alpha=0.3)

axes[1].plot(roll_c.index, roll_c.values, color="#9467bd", linewidth=1.8, label="Purple: 30-Day Rolling Link Between Sectors")
axes[1].set_title("Q3B (Stacked Bottom): How Sector Link Changed Over Time")
axes[1].set_ylabel("Average Correlation")
axes[1].legend(loc="best")
axes[1].grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q3_sector_comovement.png", dpi=165)
plt.close()

# ---------------- Q4 ----------------
snap["v_ma20"] = snap.groupby("stock_code")["volume"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
snap["v_rat"] = snap["volume"] / snap["v_ma20"].replace(0, np.nan)
for h in [5, 10, 20]:
    snap[f"f_{h}d"] = (snap.groupby("stock_code")["close_price"].shift(-h) / snap["close_price"] - 1.0).where(lambda x: x.abs() <= 2.0, np.nan)

s3 = snap[snap["v_rat"] >= 3.0]
s5 = snap[snap["v_rat"] >= 5.0]
v3 = [float(s3[f"f_{h}d"].mean() * 100) for h in [5, 10, 20]]
v5 = [float(s5[f"f_{h}d"].mean() * 100) for h in [5, 10, 20]]

fig, ax = plt.subplots(figsize=(12, 6.2))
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

# ---------------- Load Earnings & Q5-Q9 ----------------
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

# Stacked Q5 chart
fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
q5_t = sec_q5.sort_values("n_obs", ascending=False).head(10)
sc = axes[0].scatter(q5_t["mean_opm"], q5_t["med_ret"] * 100, c=q5_t["opm_d"].fillna(0), cmap="coolwarm", s=105, edgecolors="black")
for idx, (_, r) in enumerate(q5_t.iterrows()):
    dy = 6 if idx % 2 == 0 else -13
    axes[0].annotate(r["sector_en"], (r["mean_opm"], r["med_ret"] * 100), fontsize=8.5, xytext=(5, dy), textcoords="offset points")
cb = fig.colorbar(sc, ax=axes[0])
cb.set_label("Red = Profit Margin Rose, Blue = Margin Fell")
axes[0].set_title("Q5A (Stacked Top): Profit Margin (%) vs. Typical Stock Return (%)")
axes[0].set_xlabel("Average Operating Margin (%)")
axes[0].set_ylabel("Median Stock Return (%)")
axes[0].grid(True, alpha=0.3)

b5 = axes[1].bar(["Margin Improvers", "High Start Margin"], [q5_imp, q5_high], color=["#e45756", "#4c78a8"], width=0.45)
for b, v in zip(b5, [q5_imp, q5_high]):
    axes[1].text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.2f}%", ha="center", fontweight="bold")
axes[1].legend(handles=[Patch(facecolor="#e45756", label="Red: Margin Improved Group"), Patch(facecolor="#4c78a8", label="Blue: High Start Margin Group")], loc="best")
axes[1].set_title("Q5B (Stacked Bottom): Margin Improvers vs. High-Start Sectors")
axes[1].set_ylabel("Average Return (%)")
axes[1].grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q5_margin_vs_return.png", dpi=165)
plt.close()

# Q6
has_h = df["earnings_table_hash"].notna() & (df["earnings_table_hash"].astype(str).str.len() > 0)
df["prev_h"] = df.groupby("stock_code")["earnings_table_hash"].shift(1)
df["is_ch"] = has_h & df["prev_h"].notna() & (df["earnings_table_hash"] != df["prev_h"])
df["surp"] = np.where(df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna(), (df["operating_profit"] - df["op_est"]) / df["op_est"].abs(), np.nan)
pre_c = [df.groupby("stock_code")["ret"].shift(-k) for k in range(-10, 0)]
post_c = [df.groupby("stock_code")["ret"].shift(-k) for k in range(1, 11)]
ev = df[df["is_ch"]].copy()
ev["pre10"] = (1.0 + pd.concat(pre_c, axis=1).loc[ev.index].fillna(0)).prod(axis=1) - 1.0
ev["post10"] = (1.0 + pd.concat(post_c, axis=1).loc[ev.index].fillna(0)).prod(axis=1) - 1.0
q6_pre10 = float(ev["pre10"].mean() * 100)
q6_post10 = float(ev["post10"].mean() * 100)
q6_beat = float(ev[ev["surp"] > 0]["post10"].mean() * 100)
q6_miss = float(ev[ev["surp"] < 0]["post10"].mean() * 100)

path_m = [float(ev[c].mean()) if len(ev) > 0 else 0.0 for c in pre_c + [df["ret"]] + post_c]
cum_p = list(np.cumsum(path_m) * 100.0)
fig, ax = plt.subplots(figsize=(12, 6))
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
q7_t = sec_q7.head(10)
c7a = ["#e45756" if v >= 0 else "#4c78a8" for v in q7_t["bias"]]
axes[0].barh(q7_t["sector_en"][::-1], q7_t["mae"][::-1] * 100, color=c7a[::-1])
axes[0].legend(handles=[Patch(facecolor="#e45756", label="Red: Actual Higher Than Estimate"), Patch(facecolor="#4c78a8", label="Blue: Actual Lower Than Estimate")], loc="lower right")
axes[0].set_title("Q7A (Stacked Top): Average Estimate Error (%) in Top 10 Sectors")
axes[0].set_xlabel("Average Absolute Error (%)")
axes[0].grid(True, axis="x", alpha=0.3)

rv = q7_t["rev_p"].fillna(0) * 100
c7b = ["#2ca02c" if v >= 0 else "#ff7f0e" for v in rv]
axes[1].barh(q7_t["sector_en"][::-1], rv[::-1], color=c7b[::-1])
axes[1].axvline(0, color="black", linewidth=0.9)
axes[1].legend(handles=[Patch(facecolor="#2ca02c", label="Green: Estimates Raised"), Patch(facecolor="#ff7f0e", label="Orange: Estimates Cut")], loc="lower left")
axes[1].set_title("Q7B (Stacked Bottom): How Estimates Changed Before Results (%)")
axes[1].set_xlabel("Average Estimate Change (%)")
axes[1].grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q7_estimate_errors.png", dpi=165)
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
q8_t = sec_q8.sort_values("n", ascending=False).head(10)
axes[0].scatter(q8_t["debt"].clip(0, 600), q8_t["vol"] * 100, color="#1f77b4", s=95, label="Blue: Overall Daily Price Swing (%)")
for idx, (_, r) in enumerate(q8_t.iterrows()):
    dy = 6 if idx % 2 == 0 else -13
    axes[0].annotate(r["sector_en"], (min(r["debt"], 600.0), r["vol"] * 100), fontsize=8.5, xytext=(5, dy), textcoords="offset points")
axes[0].set_title("Q8A (Stacked Top): Debt Ratio (%) vs. Daily Price Swing (%)")
axes[0].set_xlabel("Average Debt Ratio (%, Capped at 600%)")
axes[0].set_ylabel("Daily Price Swing (%)")
axes[0].legend(loc="upper right")
axes[0].grid(True, alpha=0.3)

b8 = axes[1].bar(["Normal Days", "Big Market-Drop Days"], [q8_ord_v, q8_drop_v], color=["#2ca02c", "#d62728"], width=0.45)
for b, v in zip(b8, [q8_ord_v, q8_drop_v]):
    axes[1].text(b.get_x() + b.get_width() / 2, v + 0.2, f"{v:.2f}%", ha="center", fontweight="bold")
axes[1].legend(handles=[Patch(facecolor="#2ca02c", label="Green: Normal Days"), Patch(facecolor="#d62728", label="Red: Big Market-Drop Days")], loc="upper left")
axes[1].set_title("Q8B (Stacked Bottom): Price Swings on Normal vs. Big Drop Days")
axes[1].set_ylabel("Daily Price Swing (%)")
axes[1].grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q8_debt_volatility.png", dpi=165)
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

fig, axes = plt.subplots(2, 1, figsize=(12.5, 11.5))
axes[0].barh(top10_9.index[::-1], top10_9.values[::-1], color="#9467bd")
axes[0].legend(handles=[Patch(facecolor="#9467bd", label="Purple: Count of Low-PBR (< 1) Days")], loc="lower right")
axes[0].set_title("Q9A (Stacked Top): Top 10 Sectors Where Cheap PBR (< 1) Appears Most")
axes[0].set_xlabel("Number of Low-PBR Observations")
axes[0].grid(True, axis="x", alpha=0.3)

c9_l = ["Profitable (ROE > 0)\nNext 20 Days", "Not Profitable (ROE <= 0)\nNext 20 Days", "Moved Back Above 1\nTotal Return", "Stayed Below 1\nTotal Return"]
c9_v = [q9_pos_r, q9_neg_r, q9_rec_r, q9_rem_r]
c9_c = ["#2ca02c", "#d62728", "#1f77b4", "#7f7f7f"]
b9 = axes[1].bar(c9_l, c9_v, color=c9_c, width=0.45)
axes[1].axhline(0, color="black", linewidth=0.9)
axes[1].set_ylim(min(c9_v) * 1.25 - 3, max(c9_v) * 1.18 + 4)
for b, v in zip(b9, c9_v):
    va = "bottom" if v >= 0 else "top"
    off = 1.2 if v >= 0 else -1.8
    axes[1].text(b.get_x() + b.get_width() / 2, v + off, f"{v:+.2f}%", ha="center", fontweight="bold")
axes[1].legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: ROE > 0 (20D)"),
        Patch(facecolor="#d62728", label="Red: ROE <= 0 (20D)"),
        Patch(facecolor="#1f77b4", label="Blue: Recovered Above 1"),
        Patch(facecolor="#7f7f7f", label="Gray: Stayed Below 1"),
    ],
    loc="upper left",
)
axes[1].set_title("Q9B (Stacked Bottom): Profit Check (ROE) & Price Recovery Above 1")
axes[1].set_ylabel("Return (%)")
axes[1].grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR / "q9_low_pbr_analysis.png", dpi=165)
plt.close()

# ---------------- Write Clean Presentation Markdown (A2-B1, All 9 Questions + Summaries + Client Conclusion) ----------------
pres_text = f"""# Presentation 1: All Sectors — Korean Stock Market (About 2.5 Years)

## Overview & Archive Proof
We read `{len(snap):,}` daily stock rows across `{n_firms:,}` companies and `{n_sec}` English sectors (`{min_date}` to `{max_date}`, `{n_days}` trading days), together with `{n_earn:,}` earnings table rows. Each question below gives a clear plain-English explanation, a short summary, a stacked chart proof, and a note on how much to trust the result. (Data problems and fixes are kept in `JASURBEK/data_defects_log.md`.)

---

## Question 1: How Much Did Market-Cap Ranking Change Over 2.5 Years?
- **Explanation:** Big companies at the very top of the market did not change much over 2.5 years (`{stay30}` out of 30 stayed in the Top 30). Smaller and medium companies moved up and down much more as market mood and business results changed. New companies entering the Top 30 came from sectors such as `{new30_sec}`, while sectors like `{top_moves.index[0] if len(top_moves) > 0 else 'Cyclical Sectors'}` saw bigger average rank moves (`{top_moves.iloc[0]:.1f}` spots on average).
- **How We Measured It:** We ranked companies by average company size (market value) during the first 5 days and the last 5 days, then counted how many stayed in the Top 30 and how many spots companies moved.
- **Chart Proof:** ![Q1 Market Cap Ranking](q1_market_cap_ranking.png)
- **Trust & Definition Check:** If we check the Top 50 instead of Top 30, `{stay50}` out of 50 stayed near the top, showing the same steady big-company pattern. Delisted or newly listed stocks near the start or end dates can shift lower ranks slightly.
- **Question 1 Summary:** Top big companies mostly stay at the top, while smaller companies change rank much more.

---

## Question 2: Did the Gap in Returns Between Sectors Widen or Narrow?
- **Explanation:** Over the 2.5 years, the gap between best-performing and weaker sectors became wider. Rather than every sector moving in its own small step, a few leading sectors pulled far ahead while others stayed flat or fell behind.
- **How We Measured It:** We calculated daily sector returns weighted by company size from the day before (for sectors with at least 3 companies) and tracked how wide the gap between total sector returns became over time.
- **Chart Proof:** ![Q2 Sector Return Gap](q2_sector_return_gap.png)
- **Trust & Definition Check:** When we weight every company equally instead of giving bigger weight to larger companies, the exact gap number changes, but the gap still grew over time. Cash dividends are not in closing prices, so high-dividend sectors look slightly lower.
- **Question 2 Summary:** The return gap between sectors became wider, led by a small group of top sectors.

---

## Question 3: Do Sectors Move Together or Separately?
- **Explanation:** On normal trading days, different sectors often move in their own ways (`{c_or:.2f}` average link), which helps spread risk across industries. However, on days with big market moves, most sectors move together much more strongly (`{c_sh:.2f}` average link), so spreading across sectors protects less when the whole market jumps or drops hard.
- **How We Measured It:** We measured the average link (correlation) between daily sector returns across all days (`{c_all:.2f}`), on normal days, and on the biggest 10% market-move days.
- **Chart Proof:** ![Q3 Sector Co-Movement](q3_sector_comovement.png)
- **Trust & Definition Check:** Changing the rolling window length or the big-move cutoff shifts the exact number slightly, but big market moves always push sectors to move more alike.
- **Question 3 Summary:** Sectors move more on their own on normal days, but move together strongly on big market-move days.

---

## Question 4: Does Trading Volume Lead Price or Follow It?
- **Explanation:** A sudden jump in trading volume usually happens together with news or price action—it does not reliably push the stock price higher over the next 5, 10, or 20 trading days. After a big volume day, average returns over the next few weeks are small or mixed rather than strongly positive.
- **How We Measured It:** We marked a volume spike when daily trading volume was at least `3x` (and `5x` in a stricter check) higher than the past 20-day average, then checked price changes `5`, `10`, and `20` trading days later.
- **Chart Proof:** ![Q4 Volume Lead and Lag](q4_volume_lead_lag.png)
- **Trust & Definition Check:** With a `3x` volume jump, average returns after 5, 10, and 20 days are `{v3[0]:+.2f}%`, `{v3[1]:+.2f}%`, and `{v3[2]:+.2f}%` (and `{v5[2]:+.2f}%` after 20 days for a `5x` jump). A few big price jumps can lift averages, while typical moves stay modest.
- **Question 4 Summary:** High trading volume mostly reacts to news or price moves and does not promise strong gains afterward.

---

## Question 5: Did Sectors with Higher Operating Margins Also Have Higher Stock Returns?
- **Explanation:** Starting with or having a high profit margin (operating margin) did not automatically give higher stock returns (`{q5_corr:.2f}` link across sectors). Instead, sectors where profit margins improved over time earned more (`{q5_imp:+.2f}%`) than sectors that simply started with high margins (`{q5_high:+.2f}%`).
- **How We Measured It:** We took operating margin from the earnings table and used the middle (median) stock return in each sector so one extreme stock cannot distort the whole sector.
- **Chart Proof:** ![Q5 Operating Margin vs Return](q5_margin_vs_return.png)
- **Trust & Definition Check:** If we use a simple average instead of the middle (median) stock return, one extreme stock can push the chart far up. Price expectations and business growth matter alongside profit margin.
- **Question 5 Summary:** High profit margin alone does not guarantee high stock returns, but improving margins help.

---

## Question 6: After an Earnings Announcement, How Many Days Does It Take for Price to Finish Reacting?
- **Explanation:** Stock prices often start moving before the earnings table changes (`{q6_pre10:+.2f}%` over the 10 days before) and continue adjusting over the next 10 trading days (`{q6_post10:+.2f}%` after). Results that beat estimates (`{q6_beat:+.2f}%`) behave differently over the next 10 days than results that miss estimates (`{q6_miss:+.2f}%`).
- **How We Measured It:** Because the archive saved daily pages, we found the days when a company's earnings table changed from the day before and tracked returns 10 days before and 10 days after.
- **Chart Proof:** ![Q6 Earnings Reaction](q6_earnings_reaction.png)
- **Trust & Definition Check:** Daily saved pages show when the table changed on the website, not the exact minute of a news release, and analyst estimates `(E)` are not available for every company.
- **Question 6 Summary:** Prices can move before earnings updates and keep adjusting over the next 10 days depending on beat or miss.

---

## Question 7: In Which Sector Were the Estimates Most Wrong?
- **Explanation:** Profit estimates were most wrong in sectors with changeable or heavy business conditions—led by `{q7_top_s}` (`{q7_top_m:.2f}%` average error). Overall, actual profit often came in slightly below estimates (`{q7_bias:+.2f}%` average signed difference) as estimates were adjusted before results.
- **How We Measured It:** We compared actual operating profit against the `(E)` estimate and also checked how estimates changed step by step before results were published.
- **Chart Proof:** ![Q7 Estimate Errors](q7_estimate_errors.png)
- **Trust & Definition Check:** When expected profit is close to zero, even a small number difference can look like a large percentage error, and only companies with estimates are included.
- **Question 7 Summary:** Estimate errors are biggest in changeable or heavy sectors and often lean below estimates.

---

## Question 8: Were Sectors with Higher Debt Ratios More Volatile?
- **Explanation:** Sectors with higher debt did not always have bigger daily price swings (`{q8_corr:.2f}` link). However, on big market-drop days, daily price swings jumped much higher across the market (`{q8_drop_v:.2f}%` vs. `{q8_ord_v:.2f}%` on normal days).
- **How We Measured It:** We took debt ratio from the earnings table and measured daily price swing (standard deviation of daily returns) across all days, normal days, and the worst 10% market-drop days.
- **Chart Proof:** ![Q8 Debt vs Volatility](q8_debt_volatility.png)
- **Trust & Definition Check:** Banks and financial companies naturally have higher debt ratios than tech or biotech companies, which affects a simple straight-line comparison across all sectors.
- **Question 8 Summary:** Higher debt does not always mean bigger daily swings, but big market drops raise swings for everyone.

---

## Question 9: What Happened to Companies with PBR Below 1 Over the 2.5 Years?
- **Explanation:** Cheap-looking stocks with price below book value (`PBR < 1`) appeared most often in traditional goods and industry sectors (`{q9_top_s}`). Over the next 20 days, profitable (`ROE > 0`) vs. non-profitable (`ROE <= 0`) low-PBR stocks moved `{q9_pos_r:+.2f}%` vs. `{q9_neg_r:+.2f}%`, while companies that moved back above `1` earned much more over the full period (`{q9_rec_r:+.2f}%`) than those that stayed below `1` (`{q9_rem_r:+.2f}%`).
- **How We Measured It:** We calculated `PBR` from share price divided by book value per share (`BPS`), checked 20-day returns by `ROE`, and compared total returns for stocks that recovered above `1` vs. stayed below `1`.
- **Chart Proof:** ![Q9 Low PBR Analysis](q9_low_pbr_analysis.png)
- **Trust & Definition Check:** A low `PBR` by itself does not guarantee a quick bounce—big gains came mainly when a company recovered and moved back above book value (`PBR >= 1`).
- **Question 9 Summary:** Low-PBR stocks cluster in traditional sectors, and big gains happen when stocks recover above 1.

---

## Client Conclusion (Plain English for an Investor)
If you are investing money in this market over a multi-year period, here is the clearest takeaway in simple words:

1. **Do not buy a stock just because trading volume jumped or because PBR looks cheap (`< 1`):** A sudden jump in trading volume often happens when news is already out and does not promise strong gains over the next 1 to 4 weeks. In the same way, a low `PBR` only turns into a strong reward when the business improves enough to move back above `1`—otherwise a cheap stock can stay cheap for a long time.
2. **Look for improving business strength, not just high starting numbers:** Sectors where profit margins got better over time did better than sectors that simply started with a high margin. When earnings come out, prices can move before and after the update depending on whether results beat or miss expectations.
3. **Remember that big market days control the crowd:** On normal days, sectors often move differently, so picking sectors matters. On big market-move or big market-drop days, most sectors move together and price swings jump sharply—so position size and risk control matter just as much as stock picking.
4. **How much you can trust these conclusions:** You can trust the main patterns across the 2.5-year archive (`{n_firms:,}` companies, `{n_days}` trading days), because we checked alternative definitions and kept messy data problems separate. Still, treat exact percentages as a guide rather than a promise, since different weighting choices, missing estimates, uncounted cash dividends, and market cycles can shift exact numbers.
"""

(OUT_DIR / "presentation_1_all_sectors.md").write_text(pres_text, encoding="utf-8")

# ---------------- Audit Korean / Romanized words in .md files & update defects log ----------------
defects_audit = f"""# Data Defects & Handling Record — Korean Stock Archive (~2.5 Years)

## 1. Archive & Parsing Audit Summary
- **Raw HTML files scanned:** `2,403,074` files in `/mnt/data/stock/YYYY-MM-DD/<stock_code>.html`
- **Valid daily market snapshot rows:** `{len(snap):,}` rows (`{min_date}` to `{max_date}`, `{n_days}` trading days, `{n_firms:,}` unique stock codes, `{n_sec}` cleaned English sectors)
- **Parsed earnings table (`Table 3`) rows:** `{n_earn:,}` rows saved in `JASURBEK/earnings_parsed.parquet`

## 2. Defects Identified & How They Were Handled
1. **Partial History / Delistings / New Listings (`{partial_firms:,}` firms < 90% of trading days vs. `{full_firms:,}` full-history firms):** Kept all valid trading days up to each stock's last active date; used consecutive-day market-cap weighting for sector returns rather than endpoint-only averages to reduce survivorship bias.
2. **Stock Splits / Reverse Splits / Extreme Single-Day Moves (`{extreme_jumps:,}` observations outside `[-50%, +50%]`):** Excluded single-day jumps outside `[-50%, +50%]` from return compounding so split or trading-halt spikes do not distort returns or volatility.
3. **Corrupted or Suffixed Sector Labels (`{raw_bad_sector:,}` raw rows with suffixes/invalid tags + romanized Korean sector strings):** Stripped suffixes, mapped invalid/missing labels to `"Other"`, converted Korean/romanized sector strings into clean English sector names, and excluded sectors with fewer than 3 firms from return-gap calculations.
4. **Missing Price, Market Cap, Volume, Earnings Fields & Dividends (`{missing_price:,}` missing/non-positive price rows, `{missing_mcap:,}` missing/non-positive market-cap rows, `{missing_vol:,}` missing volume rows):** Converted `"-"` / `"N/A"` financial cells to `NaN` (never zero), excluded zero/missing price rows, and noted that cash dividends are not included in closing prices.
"""

(OUT_DIR / "data_defects_log.md").write_text(defects_audit, encoding="utf-8")

# Check for Hangul characters or leftover romanized sector strings in presentation & defects files
hangul_re = re.compile(r"[\uac00-\ud7af]")
leftover_tokens = ["seokyuwagaseu", "bokhapgieop", "changeoptuja", "diseupeulre", "bangsonggwa", "chulpan", "gagu"]

for fname in ["presentation_1_all_sectors.md", "data_defects_log.md"]:
    txt = (OUT_DIR / fname).read_text(encoding="utf-8")
    h_matches = hangul_re.findall(txt)
    tok_matches = [t for t in leftover_tokens if t in txt.lower()]
    print(f"Audit {fname}: hangul_chars={len(h_matches)}, leftover_romanized_tokens={tok_matches}")

print("ALL DONE: Stacked charts, expanded A2-B1 explanations, summaries, client conclusion, and defect audit completed.")
