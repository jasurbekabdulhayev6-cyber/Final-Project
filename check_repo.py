from pathlib import Path


REPO_DIR = Path(".")
INFO_CODES_DIR = REPO_DIR / "all_kompany_information_codes"
ARCHIVE_DIR = Path("/mnt/data/stock")


def check_translation_files(repo_path: Path):
    print("=== 1. TRANSLATION & DOC FILES ===")
    if not repo_path.exists():
        print("[ERROR] Repository directory not found.")
        return

    matches = []
    for p in repo_path.rglob("*"):
        if ".git" in p.parts or not p.is_file():
            continue
        name = p.name.lower()
        if name.endswith((".md", ".txt")) or any(
            k in name for k in ["uz", "en", "trans", "tarjima", "readme", "instruct", "note"]
        ):
            matches.append((str(p), p.stat().st_size))

    if matches:
        for path_str, size in sorted(matches):
            print(f"  [FOUND] {path_str} ({size} bytes)")
    else:
        print("  [NONE] No translation or markdown/text files found.")


def check_company_info_codes(info_dir: Path):
    print("\n=== 2. ALL_KOMPANY_INFORMATION_CODES ===")
    if not info_dir.exists():
        print(f"[MISSING] {info_dir}")
        return

    files = sorted(p for p in info_dir.rglob("*") if p.is_file())
    print(f"Total files: {len(files)}")
    for p in files[:20]:
        print(f"  - {p.relative_to(info_dir)} ({p.stat().st_size} bytes)")
    if len(files) > 20:
        print(f"  ... and {len(files) - 20} more files.")


def check_stock_archive(archive_path: Path, sample_days: int = 5):
    print("\n=== 3. STOCK ARCHIVE (/mnt/data/stock) ===")
    if not archive_path.exists():
        print(f"[MISSING] {archive_path}")
        return

    date_dirs = sorted(p for p in archive_path.iterdir() if p.is_dir())
    print(f"Date folders: {len(date_dirs)}")
    if not date_dirs:
        return

    print(f"Date range: {date_dirs[0].name} -> {date_dirs[-1].name}")
    sample = date_dirs[:sample_days]
    sample_count = sum(len(list(d.glob("*.html"))) for d in sample)
    avg_daily = sample_count / len(sample)
    est_total = int(avg_daily * len(date_dirs))
    print(
        f"Sample ({len(sample)} days): {sample_count} .html files "
        f"(avg ~{avg_daily:.0f}/day -> est. ~{est_total:,} files)."
    )


if __name__ == "__main__":
    check_translation_files(REPO_DIR)
    check_company_info_codes(INFO_CODES_DIR)
    check_stock_archive(ARCHIVE_DIR, sample_days=5)
