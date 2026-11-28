from __future__ import annotations

import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Liberation Sans"]
plt.rcParams["axes.unicode_minus"] = False


def norm_code(val: object) -> str:
    s = str(val or "").strip().upper()
    s = re.sub(r"\.0$", "", s)
    return s


def is_placeholder(name: str, code: str) -> bool:
    s = (name or "").strip()
    if not s or s.lower() in {"nan", "none", "null", "unknown", "company", "b"}:
        return True
    if re.fullmatch(r"company[_\s-]*\w*", s, flags=re.IGNORECASE):
        return True
    if s.upper() == code.upper():
        return True
    return False


def build_company_lookup(root: Path) -> dict[str, str]:
    lookup: dict[str, str] = {}
    code_cols = {"stock_code", "code", "ticker", "종목코드", "단축코드", "company_code", "isu_srt_cd"}
    name_cols = {
        "company_name_en", "name_en", "en_name", "company_name",
        "name", "corp_name", "종목명", "회사명", "기업명", "company"
    }
    skip_dirs = {".git", ".venv", "venv", "__pycache__", "node_modules"}

    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".csv", ".json", ".parquet"}:
            continue
        if set(p.parts) & skip_dirs:
            continue
        try:
            if p.suffix.lower() == ".csv":
                df = pd.read_csv(p, dtype=str, low_memory=False)
            elif p.suffix.lower() == ".parquet":
                df = pd.read_parquet(p).astype(str)
            else:
                raw = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(raw, dict):
                    for k, v in raw.items():
                        nk = norm_code(k)
                        if isinstance(v, str) and not is_placeholder(v, nk):
                            if nk not in lookup or (not lookup[nk].isascii() and v.isascii()):
                                lookup[nk] = v.strip()
                    continue
                elif isinstance(raw, list):
                    df = pd.DataFrame(raw).astype(str)
                else:
                    continue
        except Exception:
            continue

        cols_lower = {c.lower(): c for c in df.columns}
        c_col = next((cols_lower[k] for k in code_cols if k in cols_lower), None)
        n_col = next((cols_lower[k] for k in name_cols if k in cols_lower), None)
        if not c_col or not n_col:
            continue

        for _, r in df[[c_col, n_col]].dropna().iterrows():
            c = norm_code(r[c_col])
            n = str(r[n_col]).strip()
            if c and not is_placeholder(n, c):
                if c not in lookup or (not lookup[c].isascii() and n.isascii()):
                    lookup[c] = n

    # Fallback well-known KRX names if missing from local files
    known_krx = {
        "009150": "Samsung Electro-Mechanics",
        "009155": "Samsung Electro-Mechanics (Pref.)",
        "012450": "Hanwha Aerospace",
        "034020": "Doosan Enerbility",
        "02826K": "Samsung C&T (Pref.)",
        "402340": "SK Square",
        "329180": "HD Hyundai Heavy Industries",
        "034730": "SK Inc.",
        "03473K": "SK Inc. (Pref.)",
    }
    for k, v in known_krx.items():
        if k not in lookup or is_placeholder(lookup[k], k):
            lookup[k] = v

    return lookup


def load_base_q1_data(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, str, str]:
    # Try reusing logic or outputs from q1_jasurbek.py / q1_analysis.py
    import importlib.util

    for script_name in ["JASURBEK/q1_jasurbek.py", "q1_analysis.py"]:
        sp = root / script_name
        if sp.exists():
            txt = sp.read_text(encoding="utf-8", errors="ignore")
            # Inspect if dataset path is referenced
            m = re.search(r'["\']([^"\']+\.(?:csv|parquet))["\']', txt)
            if m and (root / m.group(1)).exists():
                pass

    # Search for main panel dataset with date, stock_code, rank, mcap, sector
    candidates = []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in {".csv", ".parquet"}:
            continue
        if any(x in p.parts for x in [".git", ".venv", "JASURBEK", "q1_q4_outputs", "LAST RESULT", "ALL EXACT RESULTS"]):
            continue
        try:
            df_head = pd.read_csv(p, nrows=5) if p.suffix.lower() == ".csv" else pd.read_parquet(p).head(5)
            cols = {c.lower() for c in df_head.columns}
            if len(cols & {"date", "stock_code", "code", "rank", "mcap", "market_cap"}) >= 3:
                candidates.append(p)
        except Exception:
            continue

    if not candidates:
        raise FileNotFoundError("Could not automatically locate main panel dataset.")

    # Pick largest dataset file
    data_path = max(candidates, key=lambda x: x.stat().st_size)
    df = pd.read_csv(data_path, dtype=str) if data_path.suffix.lower() == ".csv" else pd.read_parquet(data_path).astype(str)
    cols_map = {c.lower(): c for c in df.columns}

    date_col = cols_map.get("date")
    code_col = cols_map.get("stock_code") or cols_map.get("code")
    rank_col = cols_map.get("rank")
    mcap_col = cols_map.get("mcap") or cols_map.get("market_cap")
    sec_col = cols_map.get("sector_en") or cols_map.get("sector") or cols_map.get("gics_sector") or cols_map.get("industry")
    name_col = cols_map.get("company_name_en") or cols_map.get("company_name") or cols_map.get("name")

    df["date"] = df[date_col].astype(str).str.slice(0, 10)
    df["stock_code"] = df[code_col].map(norm_code)
    df["rank"] = pd.to_numeric(df[rank_col], errors="coerce")
    df["mcap"] = pd.to_numeric(df[mcap_col].astype(str).str.replace(",", ""), errors="coerce")
    df["sector"] = df[sec_col].astype(str).str.strip() if sec_col else "Unknown"
    df["raw_name"] = df[name_col].astype(str).str.strip() if name_col else ""

    dates = sorted(df["date"].dropna().unique())
    start_date, end_date = dates[0], dates[-1]
    d_start = df[df["date"] == start_date].copy()
    d_end = df[df["date"] == end_date].copy()
    return d_start, d_end, start_date, end_date


def main() -> None:
    root = Path(".")
    out_dir = root / "JASURBEK"
    out_dir.mkdir(exist_ok=True)

    lookup = build_company_lookup(root)
    d_start, d_end, start_date, end_date = load_base_q1_data(root)

    # Deduplicate per stock_code on each snapshot keeping best rank
    s_snap = d_start.sort_values("rank").drop_duplicates("stock_code", keep="first").copy()
    e_snap = d_end.sort_values("rank").drop_duplicates("stock_code", keep="first").copy()

    def resolve_name(row: pd.Series) -> str:
        c = row["stock_code"]
        rn = str(row.get("raw_name", "")).strip()
        if c in lookup and not is_placeholder(lookup[c], c):
            return lookup[c]
        if rn and not is_placeholder(rn, c):
            return rn
        return f"Company {c}"

    s_snap["company_name_en"] = s_snap.apply(resolve_name, axis=1)
    e_snap["company_name_en"] = e_snap.apply(resolve_name, axis=1)

    top_s = s_snap[s_snap["rank"] <= 30].copy()
    top_e = e_snap[e_snap["rank"] <= 30].copy()

    s_codes = set(top_s["stock_code"])
    e_codes = set(top_e["stock_code"])
    union_codes = sorted(s_codes | e_codes)

    comp = pd.DataFrame({"stock_code": union_codes})
    comp = comp.merge(
        s_snap[["stock_code", "company_name_en", "sector", "rank", "mcap"]],
        on="stock_code",
        how="left",
    ).rename(columns={
        "company_name_en": "name_start",
        "sector": "sector_start",
        "rank": "rank_start",
        "mcap": "mcap_start",
    })
    comp = comp.merge(
        e_snap[["stock_code", "company_name_en", "sector", "rank", "mcap"]],
        on="stock_code",
        how="left",
    ).rename(columns={
        "company_name_en": "name_end",
        "sector": "sector_end",
        "rank": "rank_end",
        "mcap": "mcap_end",
    })

    comp["company_name_en"] = comp["name_end"].fillna(comp["name_start"])
    comp["sector"] = comp["sector_end"].fillna(comp["sector_start"])
    comp["rank_gain"] = comp["rank_start"] - comp["rank_end"]
    comp["abs_rank_move"] = comp["rank_gain"].abs()

    def classify_status(r: pd.Series) -> str:
        in_s = pd.notna(r["rank_start"]) and r["rank_start"] <= 30
        in_e = pd.notna(r["rank_end"]) and r["rank_end"] <= 30
        if in_s and in_e:
            return "Retained (Still in Top 30)"
        if in_e and not in_s:
            return "Newcomer (Entered Top 30)"
        return "Dropped (Exited Top 30)"

    comp["status"] = comp.apply(classify_status, axis=1)
    comp = comp.sort_values(["rank_end", "rank_start"], na_position="last").reset_index(drop=True)

    # Save full company comparison table
    comp_cols = [
        "stock_code", "company_name_en", "sector", "status",
        "rank_start", "rank_end", "rank_gain", "mcap_start", "mcap_end"
    ]
    comp[comp_cols].to_csv(out_dir / "q1_top30_company_comparison.csv", index=False)

    # Save updated newcomers list
    newcomers = comp[comp["status"] == "Newcomer (Entered Top 30)"].copy()
    newcomers[comp_cols].to_csv(out_dir / "q1_newcomers_list.csv", index=False)

    # Sector-level summary for ranking moves (Top 30 Union)
    sec_moves = (
        comp.groupby("sector", dropna=False)
        .agg(
            companies_in_union=("stock_code", "count"),
            start_top30_count=("rank_start", lambda x: int((x <= 30).sum())),
            end_top30_count=("rank_end", lambda x: int((x <= 30).sum())),
            retained_count=("status", lambda x: int((x == "Retained (Still in Top 30)").sum())),
            newcomers_count=("status", lambda x: int((x == "Newcomer (Entered Top 30)").sum())),
            dropped_count=("status", lambda x: int((x == "Dropped (Exited Top 30)").sum())),
            mean_rank_gain=("rank_gain", "mean"),
            median_rank_gain=("rank_gain", "median"),
            mean_abs_rank_move=("abs_rank_move", "mean"),
            total_abs_rank_move=("abs_rank_move", "sum"),
            max_gain=("rank_gain", "max"),
            max_drop=("rank_gain", "min"),
        )
        .reset_index()
    )
    sec_moves["net_top30_change"] = sec_moves["end_top30_count"] - sec_moves["start_top30_count"]
    sec_moves = sec_moves.sort_values(["mean_abs_rank_move", "end_top30_count"], ascending=[False, False])
    sec_moves.to_csv(out_dir / "q1_sector_ranking_moves.csv", index=False)

    # ---------------------------------------------------------
    # CHART 1: Company-Level Top-30 Comparison (Start vs End)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(14, 11))
    plot_c = comp.copy()
    plot_c["label"] = plot_c["stock_code"] + " | " + plot_c["company_name_en"]
    plot_c["sort_key"] = plot_c["rank_end"].fillna(35 + plot_c["rank_start"].fillna(30))
    plot_c = plot_c.sort_values("sort_key", ascending=False)

    y = np.arange(len(plot_c))
    color_map = {
        "Retained (Still in Top 30)": "#1f77b4",
        "Newcomer (Entered Top 30)": "#2ca02c",
        "Dropped (Exited Top 30)": "#d62728",
    }

    for idx, (_, r) in enumerate(plot_c.iterrows()):
        c = color_map[r["status"]]
        rs, re_val = r["rank_start"], r["rank_end"]
        if pd.notna(rs) and pd.notna(re_val):
            ax.plot([rs, re_val], [idx, idx], color=c, linewidth=2.0, alpha=0.8)
        if pd.notna(rs):
            ax.scatter(rs, idx, color="#7f7f7f", s=55, zorder=3, label="Start Rank" if idx == 0 else "")
        if pd.notna(re_val):
            ax.scatter(re_val, idx, color=c, s=75, zorder=4)

    ax.axvline(30.5, color="black", linestyle="--", linewidth=1.2, alpha=0.7)
    ax.text(30.8, len(plot_c) - 1, "Top-30 Cutoff", fontsize=9, va="top")
    ax.set_yticks(y)
    ax.set_yticklabels(plot_c["label"], fontsize=8.5)
    ax.invert_xaxis()
    ax.set_xlabel("Market Cap Rank (1 = Highest, Left is Better)", fontsize=10)
    ax.set_title(
        f"Top-30 Company Comparison ({start_date} vs {end_date})\n"
        "Blue = Retained in Top 30 | Green = Newcomer | Red = Dropped Out (Grey Dot = Start Rank)",
        fontsize=11,
        fontweight="bold",
    )
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    plt.tight_layout()
    plt.savefig(out_dir / "q1_a_top30_company_comparison.png", dpi=200)
    plt.close(fig)

    # ---------------------------------------------------------
    # CHART 2: Newcomers & Their Sectors
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    nc = newcomers.sort_values("rank_end", ascending=True).copy()
    nc["label"] = nc["stock_code"] + " | " + nc["company_name_en"] + "\n(" + nc["sector"] + ")"

    y_nc = np.arange(len(nc))
    bars = axes[0].barh(y_nc, nc["rank_end"], color="#2ca02c", alpha=0.88)
    axes[0].set_yticks(y_nc)
    axes[0].set_yticklabels(nc["label"], fontsize=8.5)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Ending Rank in Top 30 (Lower = Higher Rank)")
    axes[0].set_title("Newcomers: Ending Rank & Sector", fontweight="bold")
    axes[0].grid(axis="x", linestyle=":", alpha=0.5)
    for bar, (_, r) in zip(bars, nc.iterrows()):
        gain_txt = f" (+{int(r['rank_gain'])})" if pd.notna(r["rank_gain"]) else " (New/NaN start)"
        axes[0].text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2, f"#{int(r['rank_end'])}{gain_txt}", va="center", fontsize=8)
    axes[0].set_xlim(0, 34)

    nc_sec = (
        newcomers.groupby("sector")
        .agg(count=("stock_code", "count"), total_mcap=("mcap_end", "sum"))
        .sort_values(["count", "total_mcap"], ascending=[True, True])
        .reset_index()
    )
    axes[1].barh(nc_sec["sector"], nc_sec["count"], color="#1f77b4", alpha=0.88)
    axes[1].set_xlabel("Number of Newcomer Companies")
    axes[1].set_title("Newcomers Count by Sector", fontweight="bold")
    axes[1].grid(axis="x", linestyle=":", alpha=0.5)
    for idx, r in nc_sec.iterrows():
        axes[1].text(r["count"] + 0.05, idx, f"{int(r['count'])}", va="center", fontsize=9, fontweight="bold")
    axes[1].set_xlim(0, nc_sec["count"].max() + 0.8)

    plt.tight_layout()
    plt.savefig(out_dir / "q1_b_newcomers_and_sectors.png", dpi=200)
    plt.close(fig)

    # ---------------------------------------------------------
    # CHART 3: Size of Ranking Moves by Sector
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
    sm = sec_moves.dropna(subset=["mean_abs_rank_move"]).sort_values("mean_abs_rank_move", ascending=True)

    axes[0].barh(sm["sector"], sm["mean_abs_rank_move"], color="#ff7f0e", alpha=0.9)
    axes[0].set_xlabel("Mean Absolute Rank Move (|Start Rank - End Rank|)")
    axes[0].set_title("Size of Ranking Moves by Sector (Magnitude)", fontweight="bold")
    axes[0].grid(axis="x", linestyle=":", alpha=0.5)
    for idx, (_, r) in enumerate(sm.iterrows()):
        axes[0].text(r["mean_abs_rank_move"] + 0.4, idx, f"{r['mean_abs_rank_move']:.1f} pos", va="center", fontsize=8.5)
    axes[0].set_xlim(0, sm["mean_abs_rank_move"].max() * 1.18)

    sm_dir = sec_moves.dropna(subset=["mean_rank_gain"]).sort_values("mean_rank_gain", ascending=True)
    dir_colors = ["#2ca02c" if v >= 0 else "#d62728" for v in sm_dir["mean_rank_gain"]]
    axes[1].barh(sm_dir["sector"], sm_dir["mean_rank_gain"], color=dir_colors, alpha=0.9)
    axes[1].axvline(0, color="black", linewidth=1.0)
    axes[1].set_xlabel("Mean Directional Rank Change (+ = Improved, - = Declined)")
    axes[1].set_title("Direction of Ranking Moves by Sector", fontweight="bold")
    axes[1].grid(axis="x", linestyle=":", alpha=0.5)
    for idx, (_, r) in enumerate(sm_dir.iterrows()):
        offset = 0.5 if r["mean_rank_gain"] >= 0 else -0.5
        ha = "left" if r["mean_rank_gain"] >= 0 else "right"
        axes[1].text(r["mean_rank_gain"] + offset, idx, f"{r['mean_rank_gain']:+.1f}", va="center", ha=ha, fontsize=8.5)
    lim = max(abs(sm_dir["mean_rank_gain"].min()), abs(sm_dir["mean_rank_gain"].max())) * 1.25
    axes[1].set_xlim(-lim, lim)

    plt.tight_layout()
    plt.savefig(out_dir / "q1_c_ranking_moves_by_sector.png", dpi=200)
    plt.close(fig)

    # ---------------------------------------------------------
    # SUMMARY REPORT (a, b, c)
    # ---------------------------------------------------------
    retained = comp[comp["status"] == "Retained (Still in Top 30)"]
    dropped = comp[comp["status"] == "Dropped (Exited Top 30)"]

    summary_lines = [
        f"# Question 1 Summary ({start_date} vs {end_date})",
        "",
        "## a) Company-Level Top-30 Comparison (Retained vs. Newcomers vs. Dropped)",
        f"- **Retained in Top 30:** {len(retained)} companies remained in the Top 30 across both dates.",
        f"- **Newcomers to Top 30:** {len(newcomers)} companies entered the Top 30 by {end_date}.",
        f"- **Dropped from Top 30:** {len(dropped)} companies exited the Top 30 after {start_date}.",
        "",
        "### Retained Companies Still in Top 30:",
    ]
    for _, r in retained.iterrows():
        summary_lines.append(
            f"- `{r['stock_code']}` **{r['company_name_en']}** ({r['sector']}): Rank #{int(r['rank_start'])} -> #{int(r['rank_end'])} ({r['rank_gain']:+.0f})"
        )

    summary_lines.extend([
        "",
        "### Dropped Companies (Exited Top 30):",
    ])
    for _, r in dropped.iterrows():
        end_txt = f"#{int(r['rank_end'])}" if pd.notna(r["rank_end"]) else "Outside/NaN"
        summary_lines.append(
            f"- `{r['stock_code']}` **{r['company_name_en']}** ({r['sector']}): Rank #{int(r['rank_start'])} -> {end_txt}"
        )

    summary_lines.extend([
        "",
        "## b) Newcomers and Their Sectors",
        f"- A total of **{len(newcomers)} newcomers** entered the Top 30 across **{newcomers['sector'].nunique()} sectors**.",
    ])
    for _, r in newcomers.iterrows():
        s_txt = f"#{int(r['rank_start'])}" if pd.notna(r["rank_start"]) else "NaN"
        g_txt = f"{r['rank_gain']:+.0f}" if pd.notna(r["rank_gain"]) else "NaN"
        summary_lines.append(
            f"- `{r['stock_code']}` **{r['company_name_en']}** — Sector: **{r['sector']}** | Rank: {s_txt} -> #{int(r['rank_end'])} (Gain: {g_txt})"
        )

    summary_lines.extend([
        "",
        "## c) Size of Ranking Moves by Sector",
        "- Largest average ranking move magnitudes (|Start Rank - End Rank|) occurred in:",
    ])
    for _, r in sec_moves.dropna(subset=["mean_abs_rank_move"]).head(5).iterrows():
        summary_lines.append(
            f"- **{r['sector']}**: Mean absolute move = **{r['mean_abs_rank_move']:.1f} positions**, Mean directional gain = **{r['mean_rank_gain']:+.1f}**, Net Top-30 seat change = **{int(r['net_top30_change']):+d}**"
        )

    summary_text = "\n".join(summary_lines)
    (out_dir / "q1_summary.md").write_text(summary_text, encoding="utf-8")

    print(summary_text)
    print("\nSaved files in JASURBEK/:")
    for fn in [
        "q1_top30_company_comparison.csv",
        "q1_newcomers_list.csv",
        "q1_sector_ranking_moves.csv",
        "q1_a_top30_company_comparison.png",
        "q1_b_newcomers_and_sectors.png",
        "q1_c_ranking_moves_by_sector.png",
        "q1_summary.md",
    ]:
        print(" -", (out_dir / fn).resolve())


if __name__ == "__main__":
    main()
