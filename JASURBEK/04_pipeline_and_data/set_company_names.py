from __future__ import annotations

import json
import re
from pathlib import Path
import pandas as pd

# Exact English names for the TOP-30 / Newcomer / Union companies
COMPANY_NAMES_EN: dict[str, str] = {
    "005930": "Samsung Electronics",
    "000660": "SK hynix",
    "373220": "LG Energy Solution",
    "207940": "Samsung Biologics",
    "005380": "Hyundai Motor",
    "000270": "Kia",
    "068270": "Celltrion",
    "105560": "KB Financial Group",
    "055550": "Shinhan Financial Group",
    "012330": "Hyundai Mobis",
    "035420": "NAVER",
    "005490": "POSCO Holdings",
    "032830": "Samsung Life Insurance",
    "086790": "Hana Financial Group",
    "015760": "KEPCO",
    "000810": "Samsung Fire & Marine Insurance",
    "035720": "Kakao",
    "024110": "Industrial Bank of Korea",
    "010130": "Korea Zinc",
    "034020": "Doosan Enerbility",
    "012450": "Hanwha Aerospace",
    "009150": "Samsung Electro-Mechanics",
    "009155": "Samsung Electro-Mechanics (Preferred)",
    "402340": "SK Square",
    "329180": "HD Hyundai Heavy Industries",
    "034730": "SK Inc.",
    "03473K": "SK Inc. (Preferred)",
    "028260": "Samsung C&T",
    "02826K": "Samsung C&T (Preferred)",
    "051910": "LG Chem",
    "006400": "Samsung SDI",
    "003550": "LG Corp.",
    "066570": "LG Electronics",
    "017670": "SK Telecom",
    "030200": "KT Corp.",
    "003670": "POSCO Future M",
    "096770": "SK Innovation",
    "011200": "HMM",
    "042660": "Hanwha Ocean",
    "259960": "KRAFTON",
}


def norm_code(val: object) -> str:
    s = str(val or "").strip().upper()
    return re.sub(r"\.0$", "", s)


def resolve_name(code: str, existing: str = "", cache: dict[str, str] | None = None) -> str:
    c = norm_code(code)
    if c in COMPANY_NAMES_EN:
        return COMPANY_NAMES_EN[c]
    if cache and c in cache and str(cache[c]).strip():
        val = str(cache[c]).strip()
        if not re.fullmatch(r"company[_\s-]*\w*", val, flags=re.IGNORECASE):
            return val
    ex = str(existing or "").strip()
    if ex and ex.lower() not in {"nan", "none", "null", "b"} and not re.fullmatch(r"company[_\s-]*\w*", ex, flags=re.IGNORECASE):
        return ex
    return f"Company {c}"


def main() -> None:
    out_dir = Path("JASURBEK")
    out_dir.mkdir(exist_ok=True)
    cache_path = out_dir / "en_cache.json"
    cache: dict[str, str] = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    for k, v in COMPANY_NAMES_EN.items():
        cache[k] = v
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    for csv_name in ["q1_newcomers_list.csv", "q1_top30_company_comparison.csv"]:
        p = out_dir / csv_name
        if not p.exists():
            continue
        df = pd.read_csv(p, dtype=str)
        name_col = "company_name_en" if "company_name_en" in df.columns else None
        if name_col and "stock_code" in df.columns:
            df[name_col] = [
                resolve_name(c, ex, cache)
                for c, ex in zip(df["stock_code"], df[name_col])
            ]
            df.to_csv(p, index=False)
            print(f"\n=== Updated {csv_name} ===")
            cols = [c for c in ["stock_code", "company_name_en", "sector_end", "sector", "status", "rank_start", "rank_end", "rank_gain", "mcap_end"] if c in df.columns]
            print(df[cols].to_string(index=False))


if __name__ == "__main__":
    main()
