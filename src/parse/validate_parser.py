#!/usr/bin/env python
"""
Parser Validation CLI — Test HTML parsing against expected fields.

Usage:
    python -m src.parse.validate_parser --server-root /mnt/data/stock --test-dates 2024-01-01,2024-01-02 --test-codes 005930,000660,035420
    python -m src.parse.validate_parser --server-root /mnt/data/stock --sample 100 --output validation_report.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
import pandas as pd
import json
from typing import List, Optional

from .html_parser import parse_company_page, parse_stock_list_page, CompanySnapshot


EXPECTED_FIELDS = [
    'date', 'stock_code', 'company_name', 'sector', 'close_price',
    'market_cap_100mn', 'volume', 'revenue', 'operating_profit',
    'operating_margin', 'roe', 'debt_ratio', 'eps', 'bps',
    'dividend_per_share', 'has_estimate'
]


def validate_snapshot(snapshot: CompanySnapshot, date: str, stock_code: str) -> dict:
    """Validate a single snapshot against expected fields."""
    result = {
        'date': date,
        'stock_code': stock_code,
        'company_name': snapshot.company_name,
        'sector': snapshot.sector,
        'missing_fields': [],
        'invalid_fields': [],
        'warnings': []
    }

    # Check required fields
    field_values = {
        'close_price': snapshot.close_price,
        'market_cap_100mn': snapshot.market_cap_100mn,
        'volume': snapshot.volume,
        'revenue': snapshot.revenue,
        'operating_profit': snapshot.operating_profit,
        'operating_margin': snapshot.operating_margin,
        'roe': snapshot.roe,
        'debt_ratio': snapshot.debt_ratio,
        'eps': snapshot.eps,
        'bps': snapshot.bps,
        'dividend_per_share': snapshot.dividend_per_share,
        'has_estimate': snapshot.has_estimate
    }

    for field, value in field_values.items():
        if value is None:
            result['missing_fields'].append(field)
        elif field in ['close_price', 'market_cap_100mn', 'volume'] and value <= 0:
            result['invalid_fields'].append(f"{field}={value}")
        elif field in ['operating_margin', 'roe', 'debt_ratio'] and (value < -1 or value > 10):
            result['warnings'].append(f"{field}={value:.2f} (unusual range)")

    # Check earnings table
    if snapshot.earnings_table:
        result['earnings_rows'] = len(snapshot.earnings_table)
        result['earnings_columns'] = list(snapshot.earnings_table[0].keys()) if snapshot.earnings_table else []
    else:
        result['earnings_rows'] = 0
        result['earnings_columns'] = []
        result['warnings'].append("No earnings table parsed")

    result['is_valid'] = len(result['missing_fields']) == 0 and len(result['invalid_fields']) == 0
    return result


def load_html_from_server(server_root: str, date: str, stock_code: str) -> Optional[str]:
    """Load HTML file from server directory structure."""
    # Expected structure: /mnt/data/stock/{date}/{stock_code}.html
    # or /mnt/data/stock/{stock_code}/{date}.html
    date_path = Path(server_root) / date / f"{stock_code}.html"
    if date_path.exists():
        return date_path.read_text(encoding='utf-8')

    # Try alternative structure
    alt_path = Path(server_root) / stock_code / f"{date}.html"
    if alt_path.exists():
        return alt_path.read_text(encoding='utf-8')

    # Try with .htm extension
    for p in [date_path.with_suffix('.htm'), alt_path.with_suffix('.htm')]:
        if p.exists():
            return p.read_text(encoding='utf-8')

    return None


def run_validation(
    server_root: str,
    test_dates: List[str],
    test_codes: List[str],
    output_file: Optional[str] = None
) -> pd.DataFrame:
    """Run validation on test dates and codes."""
    results = []

    total = len(test_dates) * len(test_codes)
    completed = 0

    for date in test_dates:
        for code in test_codes:
            completed += 1
            sys.stdout.write(f"\rProgress: {completed}/{total} ({date}, {code})")
            sys.stdout.flush()

            html = load_html_from_server(server_root, date, code)
            if html is None:
                results.append({
                    'date': date,
                    'stock_code': code,
                    'company_name': '',
                    'sector': '',
                    'missing_fields': ['HTML_NOT_FOUND'],
                    'invalid_fields': [],
                    'warnings': [f'File not found for {date}/{code}'],
                    'is_valid': False,
                    'earnings_rows': 0,
                    'earnings_columns': []
                })
                continue

            try:
                snapshot = parse_company_page(html, date, code)
                result = validate_snapshot(snapshot, date, code)
                results.append(result)
            except Exception as e:
                results.append({
                    'date': date,
                    'stock_code': code,
                    'company_name': '',
                    'sector': '',
                    'missing_fields': ['PARSE_ERROR'],
                    'invalid_fields': [str(e)],
                    'warnings': [],
                    'is_valid': False,
                    'earnings_rows': 0,
                    'earnings_columns': []
                })

    print()  # New line after progress

    df = pd.DataFrame(results)

    if output_file:
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"Validation report saved to {output_file}")

    return df


def print_summary(df: pd.DataFrame):
    """Print validation summary."""
    total = len(df)
    valid = df['is_valid'].sum()
    missing_html = (df['missing_fields'].apply(lambda x: 'HTML_NOT_FOUND' in x)).sum()
    parse_errors = (df['missing_fields'].apply(lambda x: 'PARSE_ERROR' in x)).sum()

    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Total tested:     {total}")
    print(f"Valid:            {valid} ({valid/total*100:.1f}%)")
    print(f"Missing HTML:     {missing_html} ({missing_html/total*100:.1f}%)")
    print(f"Parse errors:     {parse_errors} ({parse_errors/total*100:.1f}%)")

    if valid > 0:
        valid_df = df[df['is_valid']]
        # Field completeness
        all_fields = set()
        for _, row in valid_df.iterrows():
            all_fields.update(row.get('earnings_columns', []))

        print(f"\nEarnings table columns found: {sorted(all_fields)}")

        # Missing field frequency
        if 'missing_fields' in df.columns:
            all_missing = []
            for m in df['missing_fields']:
                all_missing.extend(m)
            if all_missing:
                missing_counts = pd.Series(all_missing).value_counts()
                print(f"\nMost common missing fields:")
                for field, count in missing_counts.head(10).items():
                    print(f"  {field}: {count} ({count/total*100:.1f}%)")


def sample_validation(server_root: str, sample_size: int, output_file: str):
    """Randomly sample companies and dates for validation."""
    import random

    root = Path(server_root)
    # Find all HTML files
    html_files = list(root.rglob("*.html")) + list(root.rglob("*.htm"))

    if not html_files:
        print("No HTML files found!")
        return

    # Parse date and code from paths
    samples = []
    for f in html_files:
        # Try to extract date and code from path
        parts = f.relative_to(root).parts
        if len(parts) >= 2:
            date_part = parts[0]
            code_part = parts[1].replace('.html', '').replace('.htm', '')
            if len(date_part) == 10 and date_part[4] == '-':  # YYYY-MM-DD
                samples.append((date_part, code_part))

    if not samples:
        print("Could not parse date/code from file paths")
        return

    # Random sample
    selected = random.sample(samples, min(sample_size, len(samples)))
    dates = sorted(set(d for d, _ in selected))
    codes = sorted(set(c for _, c in selected))

    print(f"Sampling {len(selected)} files across {len(dates)} dates and {len(codes)} companies")
    df = run_validation(server_root, dates, codes, output_file)
    print_summary(df)


def main():
    parser = argparse.ArgumentParser(description="Validate HTML parser against server data")
    parser.add_argument('--server-root', required=True, help='Root directory of HTML files (e.g., /mnt/data/stock)')
    parser.add_argument('--test-dates', help='Comma-separated dates (YYYY-MM-DD)')
    parser.add_argument('--test-codes', help='Comma-separated stock codes (6 digits)')
    parser.add_argument('--sample', type=int, help='Random sample size')
    parser.add_argument('--output', default='validation_report.csv', help='Output CSV file')
    parser.add_argument('--list-dates', action='store_true', help='List available dates in server root')
    parser.add_argument('--list-codes', help='List codes for a specific date')

    args = parser.parse_args()

    server_root = Path(args.server_root)
    if not server_root.exists():
        print(f"Server root not found: {server_root}")
        sys.exit(1)

    if args.list_dates:
        dates = sorted([d.name for d in server_root.iterdir() if d.is_dir()])
        print(f"Available dates ({len(dates)}):")
        for d in dates[:50]:
            print(f"  {d}")
        if len(dates) > 50:
            print(f"  ... and {len(dates) - 50} more")
        return

    if args.list_codes:
        date_dir = server_root / args.list_codes
        if date_dir.exists():
            codes = sorted([f.stem for f in date_dir.glob("*.html")] + [f.stem for f in date_dir.glob("*.htm")])
            print(f"Codes for {args.list_codes} ({len(codes)}):")
            for c in codes[:50]:
                print(f"  {c}")
            if len(codes) > 50:
                print(f"  ... and {len(codes) - 50} more")
        else:
            print(f"Date directory not found: {date_dir}")
        return

    if args.sample:
        sample_validation(str(server_root), args.sample, args.output)
        return

    if not args.test_dates or not args.test_codes:
        parser.error("--test-dates and --test-codes required (or use --sample)")

    test_dates = [d.strip() for d in args.test_dates.split(',')]
    test_codes = [c.strip().zfill(6) for c in args.test_codes.split(',')]

    print(f"Testing {len(test_dates)} dates × {len(test_codes)} codes = {len(test_dates)*len(test_codes)} combinations")
    df = run_validation(str(server_root), test_dates, test_codes, args.output)
    print_summary(df)


if __name__ == '__main__':
    main()