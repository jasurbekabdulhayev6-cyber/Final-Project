"""Analysis runner for Question 3: Sector Correlation Structure & Regime Co-Movement."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_3.png"
    print("Question 3: Sector Correlation Structure & Regime Co-Movement:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
