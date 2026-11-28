"""Analysis runner for Question 7: Operating Margin & Stock Return Relationship."""
from pathlib import Path

def main():
    chart_path = Path(__file__).resolve().parent / "Question_7.png"
    print("Question 7: Operating Margin & Stock Return Relationship:", chart_path, chart_path.exists())

if __name__ == "__main__":
    main()
