from __future__ import annotations

import json
import re
from pathlib import Path
import pandas as pd

TARGET_CODES = [
    "402340",
    "009150",
    "009155",
    "02826K",
    "012450",
    "034020",
    "329180",
    "034730",
    "03473K",
]


def norm_code(val: object) -> str:
    s = str(val or "").strip().upper()
    s = re.sub(r"\.0$", "", s)
    return s


def is_placeholder_name(name: str, code: str) -> bool:
    s = (name or "").strip()
    if not s or s.lower() in {"nan", "none", "null", "unknown", "company", "b"}:
        return True
    if re.fullmatch(r"company[_\s-]*\w*", s, flags=re.IGNORECASE):
        return True
    if s.upper() == code.upper():
        return True
    return False


def find_names_in_project(root: Path, codes: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    code_set = {norm_code(c) for c in codes}
    code_cols = {"stock_code", "code", "ticker", "종목코드", "단축코드", "company_code", "isu_srt_cd"}
    name_cols = {
        "company_name_en",
        "name_en",
        "company_name",
        "name",
        "corp_name",
        "종목명",
        "회사명",
        "기업명",
        "en_name",
        "company",
    }

    skip_dirs = {".git", ".venv", "venv", "__pycache__", "node_modules"}
    files = [
        p for p in root.rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".csv", ".json", ".parquet"}
        and not (set(p.parts) & skip_dirs)
        and "JASURBEK" not in p.parts
    ]

    for p in files:
        try:
            if p.suffix.lower() == ".csv":
                df = pd.read_csv(p, dtype=str, low_memory=False)
            elif p.suffix.lower() == ".parquet":
                df = pd.read_parquet(p)
                df = df.astype(str)
            else:
                data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(data, dict):
                    # Handle dict keyed by code or flat list inside dict
                    for k, v in data.items():
                        nk = norm_code(k)
                        if nk in code_set and isinstance(v, str) and not is_placeholder_name(v, nk):
                            found.setdefault(nk, v.strip())
                    continue
                elif isinstance(data, list):
                    df = pd.DataFrame(data).astype(str)
                else:
                    continue
        except Exception:
            continue

        cols_lower = {c.lower(): c for c in df.columns}
        c_col = next((cols_lower[k] for k in code_cols if k in cols_lower), None)
        n_col = next((cols_lower[k] for k in name_cols if k in cols_lower), None)
        if not c_col or not n_col:
            continue

        sub = df[[c_col, n_col]].dropna()
        for _, row in sub.iterrows():
            code = norm_code(row[c_col])
            name = str(row[n_col]).strip()
            if code in code_set and not is_placeholder_name(name, code):
                # Prefer ASCII/English names if available
                if code not in found or (found[code].isascii() is False and name.isascii()):
                    found[code] = name

    return found


def main() -> None:
    root = Path(".")
    out_dir = root / "JASURBEK"
    csv_path = out_dir / "q1_newcomers_list.csv"
    if not csv_path.exists():
        csv_path = out_dir / "q1_newcomers.csv"

    df = pd.read_csv(csv_path, dtype=str)
    discovered = find_names_in_project(root, TARGET_CODES)

    # Load existing en_cache if present
    cache_path = out_dir / "en_cache.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    updated_rows = []
    for idx, row in df.iterrows():
        code = norm_code(row.get("stock_code", ""))
        cur_name = str(row.get("company_name_en", "")).strip()
        new_name = discovered.get(code)

        if not new_name and code in cache and not is_placeholder_name(str(cache[code]), code):
            new_name = str(cache[code]).strip()

        if new_name and (is_placeholder_name(cur_name, code) or not cur_name.isascii()):
            df.at[idx, "company_name_en"] = new_name
            cache[code] = new_name
            updated_rows.append((code, cur_name, new_name))
        elif cur_name and not is_placeholder_name(cur_name, code):
            cache[code] = cur_name

    df.to_csv(csv_path, index=False)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Updated CSV:", csv_path.resolve())
    print("Updated company names:")
    for code, old_n, new_n in updated_rows:
        print(f"  {code}: '{old_n}' -> '{new_n}'")

    print("\nCurrent newcomers table:")
    cols = [c for c in ["stock_code", "company_name_en", "sector_end", "rank_start", "rank_end", "rank_gain", "mcap_end"] if c in df.columns]
    print(df[cols].to_string(index=False))


if __name__ == "__main__":
    main()
