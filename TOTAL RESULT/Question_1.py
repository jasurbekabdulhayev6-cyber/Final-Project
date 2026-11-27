from pathlib import Path

def main():
    png = Path(__file__).resolve().parent / "Question_1.png"
    assert png.exists() and png.stat().st_size > 0, f"Missing {png}"
    print(f"Verified {png} ({png.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
