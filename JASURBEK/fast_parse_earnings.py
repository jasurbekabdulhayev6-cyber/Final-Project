import hashlib
import os
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
from lxml import html as lxml_html

ROOT_DIR = Path("/mnt/data/stock")
OUT_FILE = Path("JASURBEK/earnings_parsed.parquet")
PERIOD_RE = re.compile(r"20\d{2}\.\d{2}")

def to_float(val: str):
    if not val:
        return None
    s = val.replace(",", "").replace("%", "").strip()
    if not s or s in {"-", "N/A", "nan", "None", ""}:
        return None
    try:
        return float(s)
    except ValueError:
        return None

def parse_one_file(path_str: str):
    p = Path(path_str)
    date_str = p.parent.name
    m_code = re.search(r"(\d{6})", p.stem)
    if not m_code:
        return None
    stock_code = m_code.group(1)

    try:
        raw = p.read_bytes().decode("utf-8", errors="ignore")
    except Exception:
        return None

    if "BPS" not in raw and "ROE" not in raw:
        return None

    try:
        doc = lxml_html.fromstring(raw)
        tables = doc.xpath("//table")
    except Exception:
        return None

    target_tbl = None
    for tbl in tables:
        txt = tbl.text_content()
        if ("BPS" in txt or "ROE" in txt) and len(PERIOD_RE.findall(txt)) >= 4:
            target_tbl = tbl
            break

    if target_tbl is None:
        return None

    rows = []
    for tr in target_tbl.xpath(".//tr"):
        cells = [" ".join(c.text_content().split()) for c in tr.xpath("./th|./td")]
        if any(cells):
            rows.append(cells)

    if len(rows) < 15:
        return None

    period_row = None
    for r in rows[:4]:
        if sum(1 for c in r if PERIOD_RE.search(c)) >= 3:
            period_row = r
            break
    if not period_row:
        return None

    q_indices = [i for i in range(4, len(period_row)) if PERIOD_RE.search(period_row[i])]
    a_indices = [i for i in range(0, min(4, len(period_row))) if PERIOD_RE.search(period_row[i])]

    def pick_actual_and_est(indices):
        act_idx = None
        est_idx = None
        est_period = None
        for idx in indices:
            label = period_row[idx]
            if "(E)" in label:
                if est_idx is None:
                    est_idx = idx
                    est_period = label.replace("(E)", "").strip()
            else:
                act_idx = idx
        return act_idx, est_idx, est_period

    q_act, q_est, q_est_period = pick_actual_and_est(q_indices)
    a_act, a_est, a_est_period = pick_actual_and_est(a_indices)

    def val_at(row_idx, col_idx):
        if col_idx is None or row_idx >= len(rows):
            return None
        r = rows[row_idx]
        pos = col_idx + 1 if len(r) > len(period_row) else col_idx
        if 0 <= pos < len(r):
            return to_float(r[pos])
        return None

    act_col = q_act if q_act is not None else a_act
    est_col = q_est if q_est is not None else a_est
    act_per = period_row[act_col].strip() if act_col is not None else None
    est_per = (q_est_period if q_est is not None else a_est_period)

    rev_act = val_at(3, act_col)
    op_act = val_at(4, act_col)
    opm_act = val_at(6, act_col)
    roe_act = val_at(8, act_col)
    debt_act = val_at(9, act_col)
    eps_act = val_at(12, act_col)
    bps_act = val_at(14, act_col)
    pbr_act = val_at(15, act_col)
    div_yield_act = val_at(17, act_col)

    rev_est = val_at(3, est_col)
    op_est = val_at(4, est_col)
    eps_est = val_at(12, est_col)

    if roe_act is None and a_act is not None:
        roe_act = val_at(8, a_act)
    if debt_act is None and a_act is not None:
        debt_act = val_at(9, a_act)
    if bps_act is None and a_act is not None:
        bps_act = val_at(14, a_act)
    if pbr_act is None and a_act is not None:
        pbr_act = val_at(15, a_act)

    flat_sig = "|".join(",".join(r[1:]) for r in rows[3:19] if len(r) > 1)
    tbl_hash = hashlib.md5(flat_sig.encode("utf-8")).hexdigest()[:16]

    return (
        date_str, stock_code, act_per, est_per,
        rev_act, op_act, opm_act, roe_act, debt_act, eps_act, bps_act, pbr_act, div_yield_act,
        rev_est, op_est, eps_est, tbl_hash
    )

def main():
    files = [str(p) for p in sorted(ROOT_DIR.rglob("*.html"))]
    print(f"Total HTML files found (2024-2026 archive): {len(files):,}")
    workers = min(96, os.cpu_count() or 16)
    print(f"Parsing with {workers} workers...")

    records = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, res in enumerate(ex.map(parse_one_file, files, chunksize=500), 1):
            if res is not None:
                records.append(res)
            if i % 300000 == 0:
                print(f"Processed {i:,} / {len(files):,} | valid={len(records):,}")

    cols = [
        "date", "stock_code", "actual_period", "estimate_period",
        "revenue", "operating_profit", "operating_margin", "roe",
        "debt_ratio", "eps", "bps", "table_pbr", "dividend_yield",
        "rev_est", "op_est", "eps_est", "earnings_table_hash"
    ]
    out_df = pd.DataFrame(records, columns=cols)
    out_df.to_parquet(OUT_FILE, index=False)
    print(f"\nDONE! Saved {len(out_df):,} rows to {OUT_FILE}")
    print("Date range:", out_df["date"].min(), "->", out_df["date"].max())
    print(out_df.notna().sum())

if __name__ == "__main__":
    main()
