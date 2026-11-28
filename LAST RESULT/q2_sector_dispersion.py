"""Question 2: Cross-Sectional Sector Return Dispersion & Spread (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

SECTORS = [
    "Semiconductors", "Electronics & IT", "Automobiles", "Bio & Pharmaceuticals",
    "Financials", "Chemicals", "Steel & Materials", "Telecommunications"
]
SPREAD = [96, 84, 73, 64, 52, 41, 34, 19]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(SECTORS[::-1], SPREAD[::-1], color="#3E8243")
    ax.set_title("Q2: Cumulative Return Spread by Sector (Full English)")
    ax.set_xlabel("Cumulative Return Spread (%)")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q2_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q2_chart.png")

if __name__ == "__main__":
    main()
