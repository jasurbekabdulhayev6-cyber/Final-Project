"""Analysis runner for Question 2: Cross-Sectional Sector Dispersion & Cumulative Spread."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_2.png"
    print("Question 2: Cross-Sectional Sector Dispersion & Cumulative Spread:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
