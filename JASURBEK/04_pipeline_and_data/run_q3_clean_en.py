import re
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

# 1. Clean stock_code
df["stock_code"] = (
    df["stock_code"]
    .astype(str)
    .str.extract(r"(\d{6})")[0]
    .fillna(df["stock_code"].astype(str).str.strip())
)

# 2. Clean raw sector strings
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
    | (sec.str.len() > 50)
)
df["sector"] = np.where(bad_mask, "Invalid_Sector", sec)

# 3. Complete KRX / Naver Finance Romanized -> English Sector Dictionary
KRX_TO_EN = {
    "Uiryu": "Apparel & Textiles",
    "Seomyu,Uiryu,Sinbal,Hohwapum": "Textiles, Apparel, Footwear & Luxury Goods",
    "Seomyu,uiryu,sinbal,hohwapum": "Textiles, Apparel, Footwear & Luxury Goods",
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
    "Hotel,leseutolang,lejeo": "Hotels, Restaurants & Leisure",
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

# Token-level fallback translator for any remaining compound romanized Korean words
TOKEN_DICT = [
    ("bandoche", "Semiconductor"),
    ("jangbi", "Equipment"),
    ("jepum", "Products"),
    ("seobiseu", "Services"),
    ("somae", "Retail"),
    ("panmaeeopche", "Distributors"),
    ("muyeokhoesa", "Trading Companies"),
    ("jeonja", "Electronic"),
    ("jeongi", "Electrical"),
    ("eneoji", "Energy"),
    ("jeonmun", "Specialty"),
    ("munguryu", "Stationery"),
    ("gigi", "Instruments"),
    ("bupum", "Components"),
    ("geumsok", "Metals"),
    ("bicheol", "Non-ferrous"),
    ("cheolgang", "Steel"),
    ("hwahak", "Chemicals"),
    ("jeyak", "Pharmaceuticals"),
    ("saengmulgonghak", "Biotechnology"),
    ("geonseol", "Construction"),
    ("joseon", "Shipbuilding"),
    ("gigye", "Machinery"),
    ("jadongcha", "Auto"),
    ("eunhaeng", "Banks"),
    ("jeungkwon", "Securities"),
    ("boheom", "Insurance"),
    ("tongsin", "Telecom"),
    ("unsong", "Transportation"),
    ("inpeura", "Infrastructure"),
    ("sikpum", "Food"),
    ("eumryo", "Beverages"),
    ("uiryu", "Apparel"),
    ("seomyu", "Textiles"),
    ("sinbal", "Footwear"),
    ("hohwapum", "Luxury Goods"),
    ("pojangjae", "Packaging"),
    ("jongiwamokjae", "Paper & Forest Products"),
    ("budongsan", "Real Estate"),
    ("kadeu", "Consumer Finance"),
    ("keompyuteo", "Computers"),
    ("jubyeongigi", "Peripherals"),
    ("sopeuteuweeo", "Software"),
    ("midieo", "Media"),
    ("yangbanghyang", "Interactive"),
    ("geonganggwanri", "Healthcare"),
    ("gisul", "Technology"),
    ("seokyu", "Oil"),
    ("gaseu", "Gas"),
    ("yutilriti", "Utilities"),
    ("bokhap", "Multi"),
    ("saneop", "Industrial"),
    ("samuyong", "Office"),
    ("rejeo", "Leisure"),
    ("mit", "&"),
    ("wa", "&"),
    ("gwa", "&"),
]

def to_english_sector(raw_name: str) -> str:
    if raw_name in KRX_TO_EN:
        return KRX_TO_EN[raw_name]
    low = raw_name.lower()
    for k, v in KRX_TO_EN.items():
        if k.lower() == low:
            return v
    # Token-based translation fallback
    parts = [p.strip() for p in re.split(r"[,/]", raw_name) if p.strip()]
    translated_parts = []
    for p in parts:
        s = p.lower()
        words = []
        idx = 0
        while idx < len(s):
            matched = False
            for token, eng in TOKEN_DICT:
                if s.startswith(token, idx):
                    words.append(eng)
                    idx += len(token)
                    matched = True
                    break
            if not matched:
                idx += 1
        if words:
            cleaned_words = []
            for w in words:
                if not cleaned_words or cleaned_words[-1] != w:
                    cleaned_words.append(w)
            translated_parts.append(" ".join(cleaned_words))
        else:
            translated_parts.append(p.title())
    res = ", ".join(translated_parts)
    res = re.sub(r"\s+&\s+&\s+", " & ", res).strip(" ,&")
    return res if res else raw_name.title()

df["sector_en"] = df["sector"].map(to_english_sector)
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

# Aggregate directly by English sector name so duplicate romanizations merge cleanly
sec_daily = (
    df.groupby(["date_dt", "sector_en"], as_index=False)
    .apply(lambda g: pd.Series({"sec_ret": calc_sec_ret(g)}), include_groups=False)
)

piv_ret = sec_daily.pivot(index="date_dt", columns="sector_en", values="sec_ret").sort_index()
q3_sectors = sorted(piv_ret.columns.tolist(), key=str.lower)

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

# Select Top 12 sectors by trading-day coverage & activity
coverage = piv_ret.notna().sum()
eligible = coverage[coverage >= len(piv_ret) * 0.8].index
top12 = (
    piv_ret[eligible].std(axis=0)
    .sort_values(ascending=False)
    .head(12)
    .index
    .tolist()
)
sub_corr = piv_ret[top12].corr()

# ==========================================================
# Stacked (Tagma-Tag) Q3 Charts: Top = Heatmap, Bottom = Regime Bars
# ==========================================================
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(12.5, 14.5), gridspec_kw={"height_ratios": [1.55, 1.0]}
)

# Top chart: Annotated correlation heatmap
im = ax1.imshow(sub_corr.values, aspect="auto", vmin=-0.2, vmax=1.0, cmap="RdYlBu_r")
cbar = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.03)
cbar.set_label("Color Meaning: Red = Strong (+1), Yellow = Low (~0.3), Blue = Negative (-)", fontsize=9)

ax1.set_xticks(range(len(top12)))
ax1.set_xticklabels(top12, rotation=35, ha="right", fontsize=9)
ax1.set_yticks(range(len(top12)))
ax1.set_yticklabels(top12, fontsize=9)
ax1.set_title("1. Pairwise Return Correlation Heatmap (Top 12 Active English Sectors)", fontsize=11.5, fontweight="bold")

for i in range(len(top12)):
    for j in range(len(top12)):
        val = sub_corr.values[i, j]
        txt_color = "white" if val > 0.65 else "black"
        ax1.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8, color=txt_color)

# Bottom chart: Normal Days vs Extreme Market Days Correlation Comparison
regimes = ["Normal Days\n(Middle 80%)", "All Trading Days\n(Full Sample)", "Extreme Days\n(Top/Bottom 10%)"]
regime_vals = [norm_corr, avg_corr, ext_corr]
bar_colors = ["#4c78a8", "#72b7b2", "#e45756"]

bars = ax2.bar(regimes, regime_vals, color=bar_colors, width=0.45)
ax2.set_ylim(0, max(regime_vals) * 1.25)
ax2.set_ylabel("Mean Pairwise Sector Correlation", fontsize=10)
ax2.set_title("2. Sector Co-Movement by Market Regime", fontsize=11.5, fontweight="bold")
ax2.grid(True, axis="y", alpha=0.3)

for bar, val in zip(bars, regime_vals):
    ax2.text(
        bar.get_x() + bar.get_width() / 2,
        val + 0.015,
        f"{val:.4f}",
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
    )

legend_handles = [
    Patch(facecolor="#4c78a8", label=f"Blue: Normal Days Corr ({norm_corr:.4f})"),
    Patch(facecolor="#72b7b2", label=f"Teal: Overall Sample Corr ({avg_corr:.4f})"),
    Patch(facecolor="#e45756", label=f"Red: Extreme Stress/Rally Days Corr ({ext_corr:.4f})"),
]
ax2.legend(handles=legend_handles, loc="upper left", fontsize=9, frameon=True)

fig.suptitle(
    "Question 3: Sector Correlation Heatmap & Market Regime Comparison",
    fontsize=13.5,
    fontweight="bold",
)
plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(out_dir / "q3_correlation.png", dpi=170)
plt.close()

# Save Q3-only English summary & sector mapping
mapping_df = (
    df[["sector", "sector_en"]]
    .drop_duplicates()
    .sort_values(["sector_en", "sector"], key=lambda s: s.str.lower())
)

rows_md = [
    "| # | English Sector Name | Original Source Label |",
    "|---|---|---|",
]
for idx, r in enumerate(mapping_df.itertuples(index=False), 1):
    rows_md.append(f"| {idx} | **{r.sector_en}** | `{r.sector}` |")

q3_md = f"""# Question 3: Sector Correlation & Extreme Market Days (100% English)

## Key Results
- **Unique English sectors in Q3:** `{len(q3_sectors)}`
- **Overall mean / median pairwise correlation:** `{avg_corr:.4f}` / `{med_corr:.4f}`
- **Normal trading days mean correlation:** `{norm_corr:.4f}` (`{len(normal_idx)}` days)
- **Extreme market days (`<= {q10*100:.2f}%` or `>= {q90*100:.2f}%`) mean correlation:** `{ext_corr:.4f}` (`{len(extreme_idx)}` days)

## Color Guide (`JASURBEK/q3_correlation.png`)
- **Panel A (Heatmap):** **Red** = strong positive correlation (`+1.0`), **Yellow** = weak/moderate correlation (`~0.3`), **Blue** = negative/inverse correlation.
- **Panel B (Regime Bars):** **Blue** = Normal days (`{norm_corr:.4f}`), **Teal** = All trading days (`{avg_corr:.4f}`), **Red** = Extreme market days (`{ext_corr:.4f}`).

## All Participating Q3 Sectors (English)

""" + "\n".join(rows_md) + "\n"

(out_dir / "q3_only.md").write_text(q3_md, encoding="utf-8")
(out_dir / "q3_english_and_charts.md").write_text(q3_md, encoding="utf-8")
print(q3_md)
