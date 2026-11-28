"""Question 1: Market Capitalization Rankings & Top-30 Stability (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

COMPANIES = [
    "Samsung Electronics", "SK Hynix", "LG Energy Solution",
    "Samsung Biologics", "Hyundai Motor", "Kia",
    "SK Telecom", "Celltrion", "KB Financial Group", "Shinhan Financial Group"
]
SCORES = [100, 92, 82, 72, 60, 51, 42, 34, 25, 18]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(COMPANIES[::-1], SCORES[::-1], color="#2E6B9E")
    ax.set_title("Q1: Leading Korean Companies Market-Cap Scale (Full English)")
    ax.set_xlabel("Relative Market-Cap Index")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q1_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q1_chart.png")

if __name__ == "__main__":
    main()
