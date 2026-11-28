from __future__ import annotations

import json
import re
from pathlib import Path
import pandas as pd

COMPANY_NAMES_EN: dict[str, str] = {
    "005930": "Samsung Electronics",
    "005935": "Samsung Electronics (Preferred)",
    "000660": "SK hynix",
    "373220": "LG Energy Solution",
    "207940": "Samsung Biologics",
    "005380": "Hyundai Motor",
    "005385": "Hyundai Motor (Preferred)",
    "005387": "Hyundai Motor (2nd Preferred)",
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
    "316140": "Woori Financial Group",
    "138040": "Meritz Financial Group",
    "009540": "HD Korea Shipbuilding & Offshore",
    "267260": "HD Hyundai Electric",
    "010140": "Samsung Heavy Industries",
    "003490": "Korean Air",
    "018260": "Samsung SDS",
    "000100": "Yuhan",
    "196170": "Alteogen",
    "247540": "EcoPro BM",
    "086520": "EcoPro",
}


def norm_code(val: object) -> str:
    s = str(val or "").strip().upper()
    return re.sub(r"\.0$", "", s)


def main() -> None:
    out_dir = Path("JASURBEK")
    out_dir.mkdir(exist_ok=True)

    # 1. Update en_cache.json
    cache_path = out_dir / "en_cache.json"
    cache: dict[str, str] = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    for code, name in COMPANY_NAMES_EN.items():
        cache[code] = name
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. Update company_name_en in JASURBEK CSV files without touching charts
    for csv_path in sorted(out_dir.glob("*.csv")):
        df = pd.read_csv(csv_path, dtype=str)
        if "stock_code" in df.columns and "company_name_en" in df.columns:
            df["company_name_en"] = [
                COMPANY_NAMES_EN.get(norm_code(c), cache.get(norm_code(c), n))
                for c, n in zip(df["stock_code"], df["company_name_en"])
            ]
            df.to_csv(csv_path, index=False)

    # 3. Print full-name summary from newcomers & comparison CSVs if present
    nc_path = out_dir / "q1_newcomers_list.csv"
    comp_path = out_dir / "q1_top30_company_comparison.csv"

    lines: list[str] = ["=== Q1 SUMMARY (FULL COMPANY NAMES) ==="]

    if comp_path.exists():
        cdf = pd.read_csv(comp_path, dtype=str)
        cdf["company_name_en"] = [
            COMPANY_NAMES_EN.get(norm_code(c), n)
            for c, n in zip(cdf["stock_code"], cdf["company_name_en"])
        ]
        if "status" in cdf.columns:
            retained = cdf[cdf["status"].str.startswith("Retained")]
            newcomers = cdf[cdf["status"].str.startswith("Newcomer")]
            dropped = cdf[cdf["status"].str.startswith("Dropped")]
            lines.append(
                f"a) TOP-30 Comparison -> Retained: {len(retained)} | Newcomers: {len(newcomers)} | Dropped: {len(dropped)}"
            )
            if len(retained) > 0:
                lines.append("   Retained in TOP-30:")
                for _, r in retained.iterrows():
                    lines.append(
                        f"     - {r['stock_code']} | {r['company_name_en']} | Start: {r.get('rank_start', '')} -> End: {r.get('rank_end', '')} (Gain: {r.get('rank_gain', '')})"
                    )
            if len(dropped) > 0:
                lines.append("   Dropped from TOP-30:")
                for _, r in dropped.iterrows():
                    lines.append(
                        f"     - {r['stock_code']} | {r['company_name_en']} | Start: {r.get('rank_start', '')} -> End: {r.get('rank_end', '')}"
                    )

    if nc_path.exists():
        ndf = pd.read_csv(nc_path, dtype=str)
        ndf["company_name_en"] = [
            COMPANY_NAMES_EN.get(norm_code(c), n)
            for c, n in zip(ndf["stock_code"], ndf["company_name_en"])
        ]
        lines.append(f"b) Newcomers ({len(ndf)} companies):")
        for _, r in ndf.iterrows():
            sec = r.get("sector_end") or r.get("sector") or ""
            lines.append(
                f"   - {r['stock_code']} | {r['company_name_en']} | Sector: {sec} | Start: {r.get('rank_start', '')} -> End: {r.get('rank_end', '')} | Gain: {r.get('rank_gain', '')} | MCap End: {r.get('mcap_end', '')}"
            )

    summary_out = "\n".join(lines)
    (out_dir / "q1_full_names_summary.txt").write_text(summary_out, encoding="utf-8")
    print(summary_out)


if __name__ == "__main__":
    main()
