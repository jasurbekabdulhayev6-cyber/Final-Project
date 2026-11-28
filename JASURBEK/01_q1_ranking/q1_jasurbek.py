from __future__ import annotations

import json
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.parse.html_parser import (
    parse_company_page,
    parse_stock_code_from_filename,
)
from src.utils.en_translator import to_english_sector
from q1_analysis import run_q1_top30_sector_analysis


SECTOR_EN_MAP = {
    "dorowacheoldounsong": "Road & Rail Transport",
    "hwahak": "Chemicals",
    "baekhwajeomgwailbansangjeom": "Department Stores & General Retail",
    "eunhaeng": "Banking",
    "seomyu,uiryu,sinbal,hohwapum": "Apparel, Footwear & Luxury Goods",
    "bangsonggwaenteoteinmeonteu": "Broadcasting & Entertainment",
    "bokhapgieop": "Conglomerates",
    "cjdaehantongun hanggonghwamulunsonggwamulryu": "Logistics, Air & Freight Transport",
    "sikpum": "Food & Beverages",
    "bicheolgeumsok": "Non-Ferrous Metals",
    "cheolgang": "Steel & Iron",
    "itseobiseu": "IT Services",
    "jeunggwon": "Securities & Brokerage",
    "handok": "Pharmaceuticals",
    "jeongi,jeonja": "Electrical & Electronics",
    "jeongijepum": "Electrical & Electronics",
    "jeonjajepum": "Semiconductors & Electronics",
    "bandochwa": "Semiconductors",
    "jadongcha": "Automobiles",
    "jaryo": "Materials",
    "geumyung": "Financial Services",
    "boheom": "Insurance",
    "saengmyeongboheom": "Life Insurance",
    "sonhaeboheom": "Non-Life Insurance",
    "tongsin": "Telecommunications",
    "geonseol": "Construction",
    "gyoyuk": "Education",
    "uiryogigi": "Medical Devices",
    "jeil": "Manufacturing",
    "unknown": "Other / Unclassified",
    "": "Other / Unclassified",
}


def clean_ascii_label(text: object, fallback: str) -> str:
    s = "" if text is None or (isinstance(text, float) and np.isnan(text)) else str(text).strip()
    s = s.split("Jaemujeongbo:")[0].strip().rstrip(")")
    cleaned = re.sub(r"[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]+", " ", s)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned if cleaned else fallback


def normalize_sector_en(raw_val: object, cache: dict[str, str]) -> str:
    s = "" if raw_val is None or (isinstance(raw_val, float) and np.isnan(raw_val)) else str(raw_val).strip()
    s = s.split("Jaemujeongbo:")[0].strip().rstrip(")")
    if s in cache:
        return cache[s]

    mapped = to_english_sector(s).split("Jaemujeongbo:")[0].strip().rstrip(")")
    key = re.sub(r"\s+", " ", mapped.lower()).strip()
    if key in SECTOR_EN_MAP:
        res = SECTOR_EN_MAP[key]
    else:
        cleaned = clean_ascii_label(mapped, "Other / Unclassified")
        low_key = cleaned.lower()
        if low_key in SECTOR_EN_MAP:
            res = SECTOR_EN_MAP[low_key]
        else:
            res = cleaned.title() if cleaned.islower() else cleaned

    cache[s] = res
    return res


def main() -> None:
    out_dir = Path("JASURBEK")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_path = out_dir / "en_cache.json"
    cache: dict[str, str] = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    comp_map_name: dict[str, str] = {}
    comp_map_sec: dict[str, str] = {}
    comp_path = PROJECT_ROOT / "data" / "all_companies_en.csv"
    if comp_path.exists():
        comp = pd.read_csv(comp_path, dtype={"code_str": str})
        comp["code_6"] = comp["code_str"].astype(str).str.zfill(6)
        for _, r in comp.drop_duplicates("code_6").iterrows():
            c6 = r["code_6"]
            if pd.notna(r.get("name_en")) and str(r.get("name_en")).strip():
                comp_map_name[c6] = clean_ascii_label(r["name_en"], f"Company {c6}")
            if pd.notna(r.get("sector_en")) and str(r.get("sector_en")).strip():
                comp_map_sec[c6] = normalize_sector_en(r["sector_en"], cache)

    root = Path("/mnt/data/stock")
    date_dirs = sorted([
        d.name for d in root.iterdir()
        if d.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.name)
    ])
    target_dates = [date_dirs[0], date_dirs[-1]]
    print(f"Start date: {target_dates[0]} | End date: {target_dates[1]}", flush=True)

    rows = []
    for d_name in target_dates:
        d_path = root / d_name
        files = sorted(d_path.glob("*.html"))
        print(f"Parsing {d_name} ({len(files)} files)...", flush=True)
        for i, f in enumerate(files, 1):
            c_str = parse_stock_code_from_filename(f)
            snap = parse_company_page(f.read_text(encoding="utf-8", errors="ignore"), d_name, c_str)
            if snap.market_cap_100mn is not None and snap.market_cap_100mn > 0:
                code6 = str(snap.stock_code).zfill(6)
                name_en = comp_map_name.get(code6) or clean_ascii_label(snap.company_name, f"Company {code6}")
                sec_en = comp_map_sec.get(code6) or normalize_sector_en(snap.sector, cache)
                rows.append({
                    "date": snap.date,
                    "stock_code": code6,
                    "company_name_en": name_en,
                    "sector_clean_en": sec_en,
                    "market_cap_100mn": float(snap.market_cap_100mn),
                })
            if i % 1000 == 0:
                print(f"  {d_name}: {i}/{len(files)} done", flush=True)

    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    df = pd.DataFrame(rows)
    res = run_q1_top30_sector_analysis(
        df=df,
        date_col="date",
        code_col="stock_code",
        name_col="company_name_en",
        sector_col="sector_clean_en",
        mcap_col="market_cap_100mn",
        top_n=30,
        window_days=5,
        out_dir=str(out_dir),
    )

    newcomers_df = res["newcomers_table"].copy()
    for col in newcomers_df.columns:
        if "sector" in col.lower():
            newcomers_df[col] = [normalize_sector_en(x, cache) for x in newcomers_df[col]]
        elif "name" in col.lower():
            newcomers_df[col] = [clean_ascii_label(x, "Company") for x in newcomers_df[col]]

    sec_new_df = res["newcomer_by_sector"].copy()
    for col in sec_new_df.columns:
        if "sector" in col.lower():
            sec_new_df[col] = [normalize_sector_en(x, cache) for x in sec_new_df[col]]

    sec_move_df = res["sector_move_top30"].copy()
    for col in sec_move_df.columns:
        if "sector" in col.lower():
            sec_move_df[col] = [normalize_sector_en(x, cache) for x in sec_move_df[col]]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    top_sec = sec_move_df.head(10).iloc[::-1]
    sec_col = "sector" if "sector" in top_sec.columns else top_sec.columns[0]
    val_col = [c for c in top_sec.columns if c != sec_col][0]
    axes[0].barh(top_sec[sec_col].astype(str), pd.to_numeric(top_sec[val_col], errors="coerce").fillna(0))
    axes[0].set_title("Top-10 Sectors by Market Cap Shift")
    axes[0].set_xlabel("Market Cap Shift (100M KRW)")

    if not sec_new_df.empty:
        s_new = sec_new_df.head(10).iloc[::-1]
        s_col = "sector" if "sector" in s_new.columns else s_new.columns[0]
        n_col = [c for c in s_new.columns if c != s_col][0]
        axes[1].barh(s_new[s_col].astype(str), pd.to_numeric(s_new[n_col], errors="coerce").fillna(0))
        axes[1].set_title("Newcomers in Top-30 by Sector")
        axes[1].set_xlabel("Count")
    else:
        axes[1].text(0.5, 0.5, "No Newcomers", ha="center", va="center")
        axes[1].set_title("Newcomers in Top-30 by Sector")

    plt.tight_layout()
    chart_file = out_dir / "q1_top30_sector_shift.png"
    plt.savefig(chart_file, dpi=180)
    plt.close(fig)

    print("\n=== Q1 SUMMARY (ENGLISH) ===", flush=True)
    print(f"Period: {res['start_date']} to {res['end_date']}")
    print(f"Retained: {res['retained_count']} | Newcomers: {res['newcomers_count']} | Dropped: {res['dropped_count']}")
    print(f"Sensitivity (+/-5d window) retained: {res['sensitivity_retained_win']}")
    print("\n--- NEWCOMERS ---")
    print(newcomers_df.to_string(index=False))
    print("\n--- NEWCOMERS BY SECTOR ---")
    print(sec_new_df.to_string(index=False))
    print("\n--- SECTOR MOVES (TOP-30 UNION) ---")
    print(sec_move_df.head(12).to_string(index=False))
    print(f"\nSaved script & chart inside: {out_dir.resolve()}")
    print(f"Chart path: {chart_file.resolve()}", flush=True)


if __name__ == "__main__":
    main()
