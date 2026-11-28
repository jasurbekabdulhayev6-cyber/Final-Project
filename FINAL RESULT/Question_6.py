"""Analysis runner for Question 6: Consensus Forecast Surprises & Accuracy."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_6.png"
    print("Question 6: Consensus Forecast Surprises & Accuracy:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
