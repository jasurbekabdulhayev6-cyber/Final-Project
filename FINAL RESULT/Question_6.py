from pathlib import Path

def main():
    png = Path(__file__).resolve().parent / "Question_6.png"
    print(f"Verified {png} ({png.stat().st_size} bytes)")

if __name__ == "__main__":
    main()