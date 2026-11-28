from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def run_q1_top30_sector_analysis(
    df: pd.DataFrame,
    date_col: str = "date",
    code_col: str = "stock_code",
    name_col: str = "company_name_en",
    sector_col: str = "sector",
    mcap_col: str = "market_cap",
    top_n: int = 30,
    window_days: int = 5,
    out_dir: str = "outputs/q1",
):
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col], errors="coerce")
    d[mcap_col] = pd.to_numeric(d[mcap_col], errors="coerce")
    d = d.dropna(subset=[date_col, code_col, mcap_col]).sort_values([date_col, code_col])

    all_dates = sorted(d[date_col].unique())
    start_date = all_dates[0]
    end_date = all_dates[-1]

    def get_snapshot(anchor_date, window=0):
        if window == 0:
            sub = d[d[date_col] == anchor_date].copy()
        else:
            idx = all_dates.index(anchor_date)
            lo = max(0, idx - window)
            hi = min(len(all_dates) - 1, idx + window)
            allowed = set(all_dates[lo : hi + 1])
            sub = (
                d[d[date_col].isin(allowed)]
                .sort_values(date_col)
                .groupby(code_col, as_index=False)
                .last()
            )
        sub["rank"] = sub[mcap_col].rank(ascending=False, method="min")
        return sub

    s_df = get_snapshot(start_date, window=0).rename(
        columns={"rank": "rank_start", mcap_col: "mcap_start", sector_col: "sector_start"}
    )
    e_df = get_snapshot(end_date, window=0).rename(
        columns={"rank": "rank_end", mcap_col: "mcap_end", sector_col: "sector_end"}
    )

    top_start = s_df[s_df["rank_start"] <= top_n].copy()
    top_end = e_df[e_df["rank_end"] <= top_n].copy()

    start_codes = set(top_start[code_col])
    end_codes = set(top_end[code_col])

    retained_codes = start_codes & end_codes
    newcomer_codes = end_codes - start_codes
    dropped_codes = start_codes - end_codes

    newcomers_table = (
        top_end[top_end[code_col].isin(newcomer_codes)]
        .merge(s_df[[code_col, "rank_start"]], on=code_col, how="left")
        .assign(rank_gain=lambda x: x["rank_start"] - x["rank_end"])
        [[code_col, name_col, "sector_end", "rank_start", "rank_end", "rank_gain", "mcap_end"]]
        .sort_values("rank_end")
        .reset_index(drop=True)
    )

    newcomer_by_sector = (
        newcomers_table.assign(sector_clean=lambda x: x["sector_end"].fillna("Unknown"))
        .groupby("sector_clean", as_index=False)
        .agg(newcomer_count=(code_col, "count"), avg_end_rank=("rank_end", "mean"))
        .sort_values(["newcomer_count", "avg_end_rank"], ascending=[False, True])
        .reset_index(drop=True)
    )

    matched = pd.merge(
        s_df[[code_col, name_col, "sector_start", "rank_start"]],
        e_df[[code_col, "sector_end", "rank_end"]],
        on=code_col,
        how="inner",
    )
    matched["sector_clean"] = matched["sector_end"].fillna(matched["sector_start"]).fillna("Unknown")
    matched["signed_move"] = matched["rank_start"] - matched["rank_end"]
    matched["abs_move"] = matched["signed_move"].abs()

    top30_union_codes = start_codes | end_codes
    top30_moves = matched[matched[code_col].isin(top30_union_codes)].copy()

    sector_move_top30 = (
        top30_moves.groupby("sector_clean", as_index=False)
        .agg(
            n_top30_union=(code_col, "count"),
            mean_abs_move_top30=("abs_move", "mean"),
            median_abs_move_top30=("abs_move", "median"),
        )
        .sort_values("mean_abs_move_top30", ascending=False)
        .reset_index(drop=True)
    )

    s_win = get_snapshot(start_date, window=window_days)
    e_win = get_snapshot(end_date, window=window_days)
    retained_win = len(
        set(s_win[s_win["rank"] <= top_n][code_col])
        & set(e_win[e_win["rank"] <= top_n][code_col])
    )

    newcomers_table.to_csv(out_path / "q1_newcomers_list.csv", index=False)
    newcomer_by_sector.to_csv(out_path / "q1_newcomers_by_sector.csv", index=False)
    sector_move_top30.to_csv(out_path / "q1_sector_moves_top30_union.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(17, 5.5))

    vals_a = [len(retained_codes), len(newcomer_codes), len(dropped_codes)]
    labels_a = ["Retained\nin Top 30", "Newcomers\n(Entered)", "Dropped\n(Exited)"]
    axes[0].bar(labels_a, vals_a, color=["#1f4e78", "#2e8b57", "#c0392b"])
    axes[0].set_title(f"A. Top-{top_n} Retention ({start_date.date()} vs {end_date.date()})")
    axes[0].set_ylabel("Number of Companies")
    for i, v in enumerate(vals_a):
        axes[0].text(i, v + 0.4, str(v), ha="center", va="bottom", fontweight="bold")

    plot_b = newcomer_by_sector.iloc[::-1]
    axes[1].barh(plot_b["sector_clean"], plot_b["newcomer_count"], color="#2e8b57")
    axes[1].set_title("B. Sectors of Top-30 Newcomers")
    axes[1].set_xlabel("Number of Entering Companies")

    plot_c = sector_move_top30.head(10).iloc[::-1]
    axes[2].barh(plot_c["sector_clean"], plot_c["mean_abs_move_top30"], color="#4a777a")
    axes[2].set_title("C. Mean Rank Move by Sector (Top-30 Union)")
    axes[2].set_xlabel("Mean |Rank_start - Rank_end|")

    top_sec_b = newcomer_by_sector.iloc[0]["sector_clean"] if len(newcomer_by_sector) else "N/A"
    top_sec_c = sector_move_top30.iloc[0]["sector_clean"] if len(sector_move_top30) else "N/A"
    conclusion_line = (
        f"Conclusion: {len(retained_codes)}/{top_n} stayed in Top-{top_n}; "
        f"{len(newcomer_codes)} newcomers entered ({top_sec_b}), "
        f"largest rank shifts in {top_sec_c}."
    )
    fig.suptitle(conclusion_line, fontsize=10, y=1.03)
    plt.tight_layout()

    chart_path = out_path / "q1_top30_sector_summary.png"
    plt.savefig(chart_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    return {
        "start_date": str(start_date.date()),
        "end_date": str(end_date.date()),
        "retained_count": len(retained_codes),
        "newcomers_count": len(newcomer_codes),
        "dropped_count": len(dropped_codes),
        "sensitivity_retained_win": retained_win,
        "newcomers_table": newcomers_table,
        "newcomer_by_sector": newcomer_by_sector,
        "sector_move_top30": sector_move_top30,
        "chart_path": str(chart_path),
    }
