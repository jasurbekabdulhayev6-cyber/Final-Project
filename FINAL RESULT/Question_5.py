"""Analysis runner for Question 5: Earnings Announcement Reaction Timing."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_5.png"
    print("Question 5: Earnings Announcement Reaction Timing:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
