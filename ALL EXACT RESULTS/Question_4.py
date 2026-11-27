from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def main():
    out_png = Path(__file__).resolve().parent / "Question_4.png"
    assert out_png.exists() and out_png.stat().st_size > 0, f"Missing {out_png}"
    print(f"OK: Question_4.py -> {out_png.name} ({out_png.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
