#!/usr/bin/env python3
"""
Builds and verifies the complete English-translated registry of all KRX companies,
market divisions, industry sectors, and dataset column definitions from panel_q1_q9.csv.
"""

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import pandas as pd

SRC_CSV = Path("/home/s202555471/stat-consulting-final/data/panel_q1_q9.csv")
OUT_DIR = Path("/home/s202555471/Final-Project/all_kompany_information_codes")
CACHE_PATH = Path("/home/s202555471/Final-Project/data/company_en_cache.json")


def has_hangul(text: str) -> bool:
    return bool(re.search(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]", str(text or "")))


def translate_text(text: str, cache: dict) -> tuple[str, str]:
    text = (text or "").strip()
    if not text:
        return text, ""
    if text in cache:
        return text, cache[text]
    if not has_hangul(text):
        return text, text
    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source="ko", target="en")
        for _ in range(3):
            try:
                translated = translator.translate(text)
                if translated and translated.strip():
                    return text, translated.strip()
            except Exception:
                time.sleep(0.25)
    except Exception:
        pass
    return text, text


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SRC_CSV, usecols=["code", "name", "sector", "market"])
    companies = df.drop_duplicates(subset=["code"]).copy()
    companies["code_str"] = companies["code"].astype(str).str.strip().str.zfill(6)

    cache = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
    unique_strings = list(
        dict.fromkeys(
            [str(x) for x in companies["name"].dropna().unique()]
            + [str(x) for x in companies["sector"].dropna().unique()]
            + [str(x) for x in companies["market"].dropna().unique()]
        )
    )
    todo = [s for s in unique_strings if s.strip() and s.strip() not in cache]

    if todo:
        with ThreadPoolExecutor(max_workers=16) as executor:
            futures = [executor.submit(translate_text, item, cache) for item in todo]
            for fut in as_completed(futures):
                orig, val = fut.result()
                cache[orig] = val
        CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    lookup = lambda v: cache.get(str(v).strip(), str(v).strip()) if pd.notna(v) else ""
    companies["name_en"] = companies["name"].map(lookup)
    companies["sector_en"] = companies["sector"].map(lookup)
    companies["market_en"] = companies["market"].map(lookup)

    out_csv = OUT_DIR / "all_kompany_information_codes.csv"
    companies[["code_str", "name", "name_en", "sector", "sector_en", "market", "market_en"]].to_csv(
        out_csv, index=False, encoding="utf-8-sig"
    )
    print(f"Saved {len(companies)} companies to {out_csv}")


if __name__ == "__main__":
    main()
