"""Analysis runner for Question 1: Market Capitalization Rankings & Top-30 Stability."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_1.png"
    print("Question 1: Market Capitalization Rankings & Top-30 Stability:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
