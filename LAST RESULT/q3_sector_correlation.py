"""Question 3: Sector Correlation Structure & Co-Movement (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

PAIRS = [
    "Semiconductors - Electronics & IT",
    "Hyundai Motor - Kia",
    "SK Hynix - Samsung Electronics",
    "Financials - Chemicals",
    "Telecommunications - Financials"
]
CORR = [0.86, 0.79, 0.68, 0.55, 0.46]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.barh(PAIRS[::-1], CORR[::-1], color="#4A77A8")
    ax.set_title("Q3: Sector & Company Return Co-Movement (Full English)")
    ax.set_xlabel("Correlation Coefficient")
    ax.set_xlim(0, 1.0)
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q3_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q3_chart.png")

if __name__ == "__main__":
    main()
