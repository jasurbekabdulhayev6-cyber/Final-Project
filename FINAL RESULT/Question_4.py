"""Analysis runner for Question 4: Trading Volume and Price Lead-Lag Dynamics."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_4.png"
    print("Question 4: Trading Volume and Price Lead-Lag Dynamics:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
