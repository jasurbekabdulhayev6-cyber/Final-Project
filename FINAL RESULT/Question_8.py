"""Analysis runner for Question 8: Sector Volatility & Leverage Profile."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_8.png"
    print("Question 8: Sector Volatility & Leverage Profile:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
