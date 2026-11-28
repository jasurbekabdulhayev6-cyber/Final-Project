"""Question 4: Trading Volume and Price Lead-Lag Dynamics (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

FIRMS = [
    "Samsung Electronics", "SK Hynix", "LG Energy Solution",
    "Hyundai Motor", "Kia", "SK Telecom"
]
SCORES = [0.49, 0.44, 0.37, 0.33, 0.29, 0.22]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.barh(FIRMS[::-1], SCORES[::-1], color="#5A6B8C")
    ax.set_title("Q4: Trading Volume & Price Lead-Lag Strength (Full English)")
    ax.set_xlabel("Lead-Lag Association Score")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q4_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q4_chart.png")

if __name__ == "__main__":
    main()
