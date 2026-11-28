"""Analysis runner for Question 9: Value Investing Comparison (PBR < 1)."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_9.png"
    print("Question 9: Value Investing Comparison (PBR < 1):", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
