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

# Only words/sectors that actually appear in Q5-Q9 checks & charts
SECTOR_EN_MAP = {
    "bokhapgieop": "Industrial Conglomerates",
    "bokhapsaneop": "Industrial Conglomerates",
    "changeoptuja": "Venture Capital & Private Equity",
    "changuptuja": "Venture Capital & Private Equity",
    "gagu": "Furniture",
    "diseupeulreipaeneol": "Display Panels",
    "diseupeulrejangbimitbupum": "Display Equipment & Components",
    "diseupeulrejangbimitbupum": "Display Equipment & Components",
    "diseupeulrejangbimitbupum ".strip(): "Display Equipment & Components",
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
    "gita": "Other",
}

def clean_sector_en(val: str) -> str:
    s = str(val).strip()
    s = s.split("Jaemujeongbo")[0].split("Bungi Gijun")[0].split("~")[0].strip()
    if s in {"", "None", "nan", "NaN", "NULL", "Invalid_Sector"} or "%" in s or "Pokdeung" in s or "Doyota" in s:
        return "Other"
    low = s.lower()
    if low in SECTOR_EN_MAP:
        return SECTOR_EN_MAP[low]
    if "diseupeulrejang" in low or "bimitbupum" in low:
        return "Display Equipment & Components"
    # Clean underscores / camelcase / title fallback
    s_clean = s.replace("_", " ").strip()
    if s_clean.lower() in SECTOR_EN_MAP:
        return SECTOR_EN_MAP[s_clean.lower()]
    return s_clean.title()

snap = pd.read_parquet(SNAP_PATH)
snap["stock_code"] = snap["stock_code"].astype(str).str.extract(r"(\d{6})")[0].fillna(snap["stock_code"].astype(str))
snap["sector_en"] = snap["sector"].map(clean_sector_en)
snap["date_dt"] = pd.to_datetime(snap["date"], errors="coerce")
snap = snap.dropna(subset=["date_dt", "close_price"]).sort_values(["stock_code", "date_dt"])
snap = snap[snap["close_price"] > 0].copy()
snap["ret"] = snap.groupby("stock_code")["close_price"].pct_change().clip(-0.50, 2.0)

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
).sort_values(["stock_code", "date_dt"]).reset_index(drop=True)

calc_opm = np.where(
    df["operating_margin"].notna(),
    df["operating_margin"],
    np.where(df["revenue"].notna() & (df["revenue"] != 0) & df["operating_profit"].notna(), df["operating_profit"] / df["revenue"] * 100.0, np.nan),
)
df["opm_clean"] = pd.Series(calc_opm).clip(-50, 80)

# ---------------- Q5 ----------------
# Use median stock cumulative return per sector so single extreme outliers don't blow up scale
stock_ret = df.groupby(["sector_en", "stock_code"], as_index=False).agg(
    s_opm=("opm_clean", "mean"),
    s_cum_ret=("ret", lambda x: float((1.0 + x.dropna()).prod() - 1.0) if len(x.dropna()) > 0 else np.nan),
)
sec_q5 = df.groupby("sector_en", as_index=False).agg(
    mean_opm=("opm_clean", "mean"),
    opm_early=("opm_clean", lambda x: x.dropna().iloc[:20].mean() if len(x.dropna()) >= 5 else np.nan),
    opm_late=("opm_clean", lambda x: x.dropna().iloc[-20:].mean() if len(x.dropna()) >= 5 else np.nan),
    n_obs=("ret", "count"),
)
med_sec_ret = stock_ret.groupby("sector_en", as_index=False)["s_cum_ret"].median().rename(columns={"s_cum_ret": "med_cum_ret"})
sec_q5 = pd.merge(sec_q5, med_sec_ret, on="sector_en", how="inner")
sec_q5 = sec_q5[(sec_q5["n_obs"] >= 300) & sec_q5["mean_opm"].notna() & sec_q5["med_cum_ret"].notna()].copy()
sec_q5["opm_delta"] = sec_q5["opm_late"] - sec_q5["opm_early"]

q5_corr = float(sec_q5["mean_opm"].corr(sec_q5["med_cum_ret"]))
within_corrs = []
for _, g in stock_ret.groupby("sector_en"):
    sub = g.dropna(subset=["s_opm", "s_cum_ret"])
    if len(sub) >= 10 and sub["s_opm"].std() > 0 and sub["s_cum_ret"].std() > 0:
        within_corrs.append(float(sub["s_opm"].corr(sub["s_cum_ret"])))
q5_within = float(np.mean(within_corrs)) if within_corrs else np.nan

imp_ret = float(sec_q5[sec_q5["opm_delta"] >= sec_q5["opm_delta"].median()]["med_cum_ret"].mean())
high_ret = float(sec_q5[sec_q5["opm_early"] >= sec_q5["opm_early"].median()]["med_cum_ret"].mean())

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.45, 1.0]})
q5_top = sec_q5.sort_values("n_obs", ascending=False).head(10)
sc = ax1.scatter(
    q5_top["mean_opm"],
    q5_top["med_cum_ret"] * 100,
    c=q5_top["opm_delta"].fillna(0),
    cmap="coolwarm",
    s=110,
    edgecolors="black",
)
# Stagger annotations cleanly to avoid overlap
offsets_q5 = [(6, 6), (6, -12), (-45, 8), (6, 4), (-35, -14), (6, 7), (6, -10), (-40, 6), (6, 5), (-30, -12)]
for idx, (_, r) in enumerate(q5_top.iterrows()):
    dx, dy = offsets_q5[idx % len(offsets_q5)]
    ax1.annotate(
        r["sector_en"],
        (r["mean_opm"], r["med_cum_ret"] * 100),
        fontsize=8.5,
        xytext=(dx, dy),
        textcoords="offset points",
    )
cb = fig.colorbar(sc, ax=ax1)
cb.set_label("Red = Margin Rose, Blue = Margin Fell")
ax1.set_title("Q5A: Operating Margin (%) vs. Median Sector Return (%)")
ax1.set_xlabel("Mean Operating Margin (%)")
ax1.set_ylabel("Median Stock Cumulative Return (%)")
ax1.grid(True, alpha=0.3)

bars5 = ax2.bar(
    ["Margin Improvers\n(Top Half Delta)", "High Initial Margin\n(Top Half Start)"],
    [imp_ret * 100, high_ret * 100],
    color=["#e45756", "#4c78a8"],
    width=0.5,
)
for b, v in zip(bars5, [imp_ret * 100, high_ret * 100]):
    ax2.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.2f}%", ha="center", va="bottom", fontweight="bold")
ax2.legend(
    handles=[
        Patch(facecolor="#e45756", label="Red: Margin Improved Group"),
        Patch(facecolor="#4c78a8", label="Blue: High Initial Margin Group"),
    ],
    loc="best",
    frameon=True,
)
ax2.set_title("Q5B: Margin Improvers vs. High-Start Sectors")
ax2.set_ylabel("Mean Median-Return (%)")
ax2.grid(True, axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR / "q5_margin_vs_return.png", dpi=165)
plt.close()

# ---------------- Q7 ----------------
q7_df = df[df["op_est"].notna() & (df["op_est"].abs() > 0) & df["operating_profit"].notna()].copy()
q7_df["err_signed"] = ((q7_df["operating_profit"] - q7_df["op_est"]) / q7_df["op_est"].abs()).clip(-5.0, 5.0)
q7_df["err_abs"] = q7_df["err_signed"].abs()

q7_rev = df[df["op_est"].notna() & df["estimate_period"].notna()].sort_values(["stock_code", "estimate_period", "date_dt"]).copy()
q7_rev["prev_est"] = q7_rev.groupby(["stock_code", "estimate_period"])["op_est"].shift(1)
q7_rev["rev_pct"] = np.where(
    q7_rev["prev_est"].notna() & (q7_rev["prev_est"].abs() > 0),
    ((q7_rev["op_est"] - q7_rev["prev_est"]) / q7_rev["prev_est"].abs()).clip(-3.0, 3.0),
    np.nan,
)

sec_q7 = q7_df.groupby("sector_en", as_index=False).agg(
    mae=("err_abs", "mean"),
    bias=("err_signed", "mean"),
    n_obs=("err_signed", "count"),
)
rev_sec = q7_rev.groupby("sector_en", as_index=False).agg(mean_rev=("rev_pct", "mean"))
sec_q7 = pd.merge(sec_q7, rev_sec, on="sector_en", how="left")
sec_q7 = sec_q7[sec_q7["n_obs"] >= 30].sort_values("mae", ascending=False).reset_index(drop=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.25, 1.0]})
q7_top = sec_q7.head(10)
cols7 = ["#e45756" if v >= 0 else "#4c78a8" for v in q7_top["bias"]]
ax1.barh(q7_top["sector_en"][::-1], q7_top["mae"][::-1] * 100, color=cols7[::-1])
ax1.legend(
    handles=[
        Patch(facecolor="#e45756", label="Red: Positive Bias (Actual > Estimate)"),
        Patch(facecolor="#4c78a8", label="Blue: Negative Bias (Actual < Estimate)"),
    ],
    loc="lower right",
    frameon=True,
)
ax1.set_title("Q7A: Mean Absolute Estimate Error (%) Across Highest-Error Sectors")
ax1.set_xlabel("Mean Absolute Error (%)")
ax1.grid(True, axis="x", alpha=0.3)

rev_vals = q7_top["mean_rev"].fillna(0) * 100
cols7b = ["#2ca02c" if v >= 0 else "#ff7f0e" for v in rev_vals]
ax2.barh(q7_top["sector_en"][::-1], rev_vals[::-1], color=cols7b[::-1])
ax2.axvline(0, color="black", linewidth=0.9)
ax2.legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: Upward Estimate Revisions"),
        Patch(facecolor="#ff7f0e", label="Orange: Downward Estimate Revisions"),
    ],
    loc="lower left",
    frameon=True,
)
ax2.set_title("Q7B: Mean Sequential Estimate Revision (%)")
ax2.set_xlabel("Mean Revision (%)")
ax2.grid(True, axis="x", alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR / "q7_estimate_errors.png", dpi=165)
plt.close()

# ---------------- Q8 ----------------
mkt_s = df.groupby("date_dt")["ret"].mean()
drop_cut = float(mkt_s.quantile(0.10))
drop_set = set(mkt_s[mkt_s <= drop_cut].index)
df["is_drop"] = df["date_dt"].isin(drop_set)

sec_q8 = df.groupby("sector_en", as_index=False).agg(
    mean_debt=("debt_ratio", "mean"),
    vol_all=("ret", "std"),
    vol_drop=("ret", lambda x: float(x[df.loc[x.index, "is_drop"]].std())),
    vol_ord=("ret", lambda x: float(x[~df.loc[x.index, "is_drop"]].std())),
    n_obs=("ret", "count"),
)
sec_q8 = sec_q8[(sec_q8["n_obs"] >= 300) & sec_q8["mean_debt"].notna()].copy()
sec_q8["debt_cap"] = sec_q8["mean_debt"].clip(0, 600)
q8_corr = float(sec_q8["debt_cap"].corr(sec_q8["vol_all"]))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.3, 1.0]})
q8_top = sec_q8.sort_values("n_obs", ascending=False).head(10)
ax1.scatter(q8_top["debt_cap"], q8_top["vol_all"] * 100, color="#1f77b4", s=85, label="Blue: Overall Volatility (%)")
ax1.scatter(q8_top["debt_cap"], q8_top["vol_drop"] * 100, color="#d62728", marker="^", s=85, label="Red Triangle: Sharp-Drop Volatility (%)")
for idx, (_, r) in enumerate(q8_top.iterrows()):
    dy = 6 if idx % 2 == 0 else -13
    ax1.annotate(r["sector_en"], (r["debt_cap"], r["vol_all"] * 100), fontsize=8.5, xytext=(5, dy), textcoords="offset points")
ax1.set_title("Q8A: Debt Ratio (%) vs. Return Volatility (%)")
ax1.set_xlabel("Mean Debt Ratio (%, capped at 600%)")
ax1.set_ylabel("Daily Return Volatility (%)")
ax1.legend(loc="upper right", frameon=True)
ax1.grid(True, alpha=0.3)

drop_v = float(df[df["is_drop"]]["ret"].std() * 100)
ord_v = float(df[~df["is_drop"]]["ret"].std() * 100)
bars8 = ax2.bar(["Ordinary Days\n(90%)", "Sharp-Drop Days\n(Bottom 10%)"], [ord_v, drop_v], color=["#2ca02c", "#d62728"], width=0.45)
for b, v in zip(bars8, [ord_v, drop_v]):
    ax2.text(b.get_x() + b.get_width() / 2, v + 0.2, f"{v:.2f}%", ha="center", va="bottom", fontweight="bold")
ax2.legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: Ordinary Market Days"),
        Patch(facecolor="#d62728", label="Red: Sharp-Drop Days"),
    ],
    loc="upper left",
    frameon=True,
)
ax2.set_title("Q8B: Volatility in Sharp-Drop vs. Ordinary Days")
ax2.set_ylabel("Daily Volatility (%)")
ax2.grid(True, axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR / "q8_debt_volatility.png", dpi=165)
plt.close()

# ---------------- Q9 ----------------
pbr_calc = np.where(df["bps"].notna() & (df["bps"] > 0), df["close_price"] / df["bps"], np.nan)
df["pbr"] = pd.Series(pbr_calc).clip(0.01, 50.0)
df["is_low_pbr"] = df["pbr"] < 1.0
df["fwd_20d"] = (df.groupby("stock_code")["close_price"].shift(-20) / df["close_price"] - 1.0).clip(-0.80, 3.0)

low_pbr_df = df[df["is_low_pbr"]].copy()
top10_low = low_pbr_df["sector_en"].value_counts().head(10)

pos_roe_20d = float(low_pbr_df[low_pbr_df["roe"] > 0]["fwd_20d"].mean() * 100) if (low_pbr_df["roe"] > 0).any() else 0.0
neg_roe_20d = float(low_pbr_df[low_pbr_df["roe"] <= 0]["fwd_20d"].mean() * 100) if (low_pbr_df["roe"] <= 0).any() else 0.0

ever_lt1 = df.groupby("stock_code")["is_low_pbr"].any()
final_pbr = df.groupby("stock_code")["pbr"].last()
rec_ids = set(ever_lt1[ever_lt1 & (final_pbr.reindex(ever_lt1.index) >= 1.0)].index)
rem_ids = set(ever_lt1[ever_lt1 & (final_pbr.reindex(ever_lt1.index) < 1.0)].index)

rec_ret = float(df[df["stock_code"].isin(rec_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100) if rec_ids else 0.0
rem_ret = float(df[df["stock_code"].isin(rem_ids)].groupby("stock_code")["ret"].apply(lambda s: (1.0 + s.dropna()).prod() - 1.0).mean() * 100) if rem_ids else 0.0

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.2, 1.0]})
clean_y_labels = [
    "Display Equipment & Components" if str(lbl).lower().startswith("diseupeul") else str(lbl)
    for lbl in top10_low.index[::-1]
]
ax1.barh(clean_y_labels, top10_low.values[::-1], color="#9467bd")
ax1.legend(
    handles=[Patch(facecolor="#9467bd", label="Purple: PBR < 1 Observation Count")],
    loc="lower right",
    frameon=True,
)
ax1.set_title("Q9A: Top 10 Sectors by PBR < 1 Clustering")
ax1.set_xlabel("Observation Count (PBR < 1)")
ax1.grid(True, axis="x", alpha=0.3)

comp_labels = ["Positive ROE\n(20D Fwd)", "Negative ROE\n(20D Fwd)", "Recovered PBR\n(Cum Ret)", "Stayed Low PBR\n(Cum Ret)"]
comp_vals = [pos_roe_20d, neg_roe_20d, rec_ret, rem_ret]
comp_cols = ["#2ca02c", "#d62728", "#1f77b4", "#7f7f7f"]
bars9 = ax2.bar(comp_labels, comp_vals, color=comp_cols, width=0.55)
ax2.axhline(0, color="black", linewidth=0.9)
ax2.set_ylim(min(comp_vals) * 1.25 - 2, max(comp_vals) * 1.18 + 3)
for b, v in zip(bars9, comp_vals):
    va = "bottom" if v >= 0 else "top"
    off = 1.2 if v >= 0 else -1.8
    ax2.text(b.get_x() + b.get_width() / 2, v + off, f"{v:.2f}%", ha="center", va=va, fontsize=8.5, fontweight="bold")
ax2.legend(
    handles=[
        Patch(facecolor="#2ca02c", label="Green: Positive ROE 20D Return"),
        Patch(facecolor="#d62728", label="Red: Negative ROE 20D Return"),
        Patch(facecolor="#1f77b4", label="Blue: PBR Recovered Group"),
        Patch(facecolor="#7f7f7f", label="Gray: Stayed Low PBR Group"),
    ],
    loc="upper left",
    fontsize=8,
    frameon=True,
)
ax2.set_title("Q9B: ROE Split & PBR Recovery Comparison (%)")
ax2.set_ylabel("Return (%)")
ax2.grid(True, axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR / "q9_low_pbr_analysis.png", dpi=165)
plt.close()

# Update English summary & detailed report ready for Q1-Q9 merging later
upd_md = f"""# Financial Statement Analysis (Q5–Q9) — Cleaned & Expanded (English)

## Q5: Operating Margin vs. Cumulative Return
- **Sector correlation (mean operating margin vs. median stock cumulative return):** `{q5_corr:.4f}`
- **Within-sector correlation mean:** `{q5_within:.4f}`
- **Margin improvers vs. high initial margin sectors:** `{imp_ret*100:.2f}%` vs. `{high_ret*100:.2f}%`
- **Chart (`JASURBEK/q5_margin_vs_return.png`):** Left scatter uses median stock return to avoid single-outlier distortion; right bars compare margin improvers (red) vs. high-start margin sectors (blue).

## Q6: Earnings Announcement Reaction (-10d to +10d)
- **Chart (`JASURBEK/q6_earnings_reaction.png`):** Red line = cumulative return path around earnings table change (Day 0); dashed black line = table change date.

## Q7: Estimate Errors & Revisions by Sector
- **Chart (`JASURBEK/q7_estimate_errors.png`):** Left bars show mean absolute error (red = positive signed bias, blue = negative signed bias); right bars show mean estimate revision (green = upward, orange = downward).

## Q8: Debt Ratio vs. Return Volatility
- **Sector debt-to-volatility correlation:** `{q8_corr:.4f}`
- **Ordinary days vs. sharp-drop days volatility:** `{ord_v:.2f}%` vs. `{drop_v:.2f}%`
- **Chart (`JASURBEK/q8_debt_volatility.png`):** Left shows debt ratio vs. volatility (blue circle = all days, red triangle = sharp-drop days); right compares ordinary days (green) vs. sharp-drop days (red).

## Q9: PBR < 1 Over the 2.5 Years
- **Chart (`JASURBEK/q9_low_pbr_analysis.png`):** Left bars (purple) show top 10 sectors by PBR < 1 count; right bars compare positive ROE (green) vs. negative ROE (red) 20-day forward returns, and PBR-recovered (blue) vs. persistently low-PBR (gray) returns.
"""

(OUT_DIR / "q5_q9_detailed_report.md").write_text(upd_md, encoding="utf-8")
(OUT_DIR / "summary_q5_q9.md").write_text(upd_md, encoding="utf-8")
print("Regenerated Q5, Q7, Q8, Q9 charts and English summaries cleanly.")
