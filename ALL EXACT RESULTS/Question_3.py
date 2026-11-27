"""Standalone script for Question 3: Sector Correlation Changes and Extreme Days."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.run_full_pipeline import Pipeline


def main():
    pipe = Pipeline(str(ROOT / "config.yaml"))
    pipe.stage1_parse(force=False)
    pipe.stage2_clean(force=False)
    pipe.stage3_returns(force=False)
    try:
        pipe.stage4_earnings(force=False)
    except Exception:
        pass

    out_dir = ROOT / "questions"
    out_dir.mkdir(exist_ok=True)
    png_path = out_dir / f"Question_3.png"

    res = getattr(pipe, f"run_question3")()

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)

    if 3 == 1:
        s = res.get("summary", {})
        vals = [s.get("n_stayed_in_top", 0), s.get("n_newcomers", 0), s.get("n_dropouts", 0)]
        ax.bar(["Stayed in Top 30", "Newcomers", "Dropouts"], vals, color=["#1f4e78", "#2e8b57", "#c0392b"])
        ax.set_ylabel("Companies")
        ax.set_title("Q1: Top-30 Market Cap Constituents Turnover")
        print("Q1_SUMMARY:", s)
    elif 3 == 2:
        disp = res.get("dispersion", pd.DataFrame())
        if isinstance(disp, pd.DataFrame) and not disp.empty:
            y_col = "dispersion" if "dispersion" in disp.columns else disp.select_dtypes(include=[np.number]).columns[0]
            ax.plot(range(len(disp)), disp[y_col].values, marker="o", linewidth=2, color="#1f4e78")
            ax.set_xlabel("Period")
            ax.set_ylabel(str(y_col))
            print("Q2_MEAN:", float(disp[y_col].mean()))
        ax.set_title("Q2: Cross-Sector Return Dispersion Over Time")
    elif 3 == 3:
        corr = res.get("corr_matrix", pd.DataFrame())
        if isinstance(corr, pd.DataFrame) and not corr.empty:
            num_df = corr.select_dtypes(include=[np.number])
            im = ax.imshow(num_df.values, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
            fig.colorbar(im, ax=ax, label="Correlation")
            print("Q3_SHAPE:", num_df.shape)
        ax.set_title("Q3: Sector Return Correlation Matrix")
    elif 3 == 4:
        ll = res.get("lead_lag", pd.DataFrame())
        if isinstance(ll, pd.DataFrame) and not ll.empty:
            num_cols = ll.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                ax.hist(ll[num_cols[0]].dropna(), bins=25, color="#2b5c8f", edgecolor="white")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel("Count")
            print("Q4_ROWS:", len(ll), "SIG:", int(ll["significant"].sum()) if "significant" in ll.columns else 0)
        ax.set_title("Q4: Volume-Price Lead-Lag Distribution")
    elif 3 == 5:
        rx = res.get("reactions", pd.DataFrame())
        if isinstance(rx, pd.DataFrame) and not rx.empty:
            num_cols = rx.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                ax.hist(rx[num_cols[0]].dropna(), bins=25, color="#2a7b88", edgecolor="white")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel("Count")
            print("Q5_ROWS:", len(rx))
        ax.set_title("Q5: Earnings Announcement Return Reactions")
    elif 3 == 6:
        ee = res.get("estimate_errors", pd.DataFrame())
        if isinstance(ee, pd.DataFrame) and not ee.empty:
            num_cols = ee.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                ax.hist(ee[num_cols[0]].dropna(), bins=25, color="#5c4d7d", edgecolor="white")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel("Count")
            print("Q6_ROWS:", len(ee))
        ax.set_title("Q6: Analyst Estimate Error Distribution")
    elif 3 == 7:
        mr = res.get("margin_results", pd.DataFrame())
        if isinstance(mr, pd.DataFrame) and not mr.empty:
            num_cols = mr.select_dtypes(include=[np.number]).columns
            if len(num_cols) >= 2:
                ax.scatter(mr[num_cols[0]], mr[num_cols[1]], alpha=0.7, color="#1d6996")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel(str(num_cols[1]))
            print("Q7_ROWS:", len(mr))
        ax.set_title("Q7: Operating Margin vs. Forward Returns")
    elif 3 == 8:
        dr = res.get("debt_results", pd.DataFrame())
        if isinstance(dr, pd.DataFrame) and not dr.empty:
            num_cols = dr.select_dtypes(include=[np.number]).columns
            if len(num_cols) >= 2:
                ax.scatter(dr[num_cols[0]], dr[num_cols[1]], alpha=0.7, color="#9e3d4f")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel(str(num_cols[1]))
            print("Q8_ROWS:", len(dr))
        ax.set_title("Q8: Debt Ratio vs. Return Volatility")
    elif 3 == 9:
        pbr = res.get("pbr_results", pd.DataFrame())
        if isinstance(pbr, pd.DataFrame) and not pbr.empty:
            num_cols = pbr.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                ax.hist(pbr[num_cols[0]].dropna(), bins=25, color="#2e6f40", edgecolor="white")
                ax.set_xlabel(str(num_cols[0]))
                ax.set_ylabel("Count")
            print("Q9_ROWS:", len(pbr))
        ax.set_title("Q9: PBR < 1 Company Return Outcomes")

    fig.tight_layout()
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
    print(f"OK: Question_3.py -> Question_3.png")


if __name__ == "__main__":
    main()
