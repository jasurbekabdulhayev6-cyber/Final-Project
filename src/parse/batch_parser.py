"""
Batch Parsing — Process all HTML files from server archive.

This module provides the main entry point for parsing ~1.5M HTML files.
It handles:
- Directory traversal (date/stock_code structure)
- Parallel processing
- Incremental checkpointing
- Defect logging integration
"""
from __future__ import annotations

import os
import re
import gc
from pathlib import Path
from typing import Optional, List, Dict, Any
from dataclasses import asdict
import pandas as pd
from tqdm import tqdm
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

from .html_parser import parse_company_page, parse_date_from_path, parse_stock_code_from_filename, CompanySnapshot
from .earnings_parser import parse_earnings_table
from ..clean.defect_logger import get_logger


def find_html_files(server_root: str, start_date: str = None, end_date: str = None) -> List[Dict[str, str]]:
    """
    Find all HTML files in server archive.

    Expected structure: /mnt/data/stock/YYYY-MM-DD/XXXXXX.html

    Returns list of dicts: {filepath, date, stock_code}
    """
    root = Path(server_root)
    files = []

    # Get date directories
    date_dirs = [d for d in root.iterdir() if d.is_dir() and re.match(r'^\d{4}-\d{2}-\d{2}$', d.name)]

    if start_date:
        date_dirs = [d for d in date_dirs if d.name >= start_date]
    if end_date:
        date_dirs = [d for d in date_dirs if d.name <= end_date]

    date_dirs = sorted(date_dirs)

    for date_dir in date_dirs:
        date_str = date_dir.name
        for html_file in date_dir.glob("*.html"):
            code = parse_stock_code_from_filename(html_file.name)
            if code:
                files.append({
                    'filepath': str(html_file),
                    'date': date_str,
                    'stock_code': code
                })

    return files


def parse_single_file(file_info: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """
    Parse a single HTML file.

    Returns dict with snapshot data or None if failed.
    """
    try:
        filepath = file_info['filepath']
        date = file_info['date']
        stock_code = file_info['stock_code']

        html = Path(filepath).read_text(encoding='utf-8')

        # Parse company snapshot
        snapshot = parse_company_page(html, date, stock_code)

        # Also parse earnings table for hash tracking
        earnings_record = parse_earnings_table(html, date, stock_code)

        # Convert to dict
        result = asdict(snapshot)
        result['earnings_table_hash'] = earnings_record.table_hash

        return result

    except Exception as e:
        logger = get_logger()
        try:
            logger.log_parse_error(
            date=file_info.get('date', ''),
            stock_code=file_info.get('stock_code', ''),
            error_type=type(e).__name__,
            error_message=str(e),
            context={'filepath': file_info.get('filepath', '')}
        )
        except TypeError:
            pass
        return None


def parse_all_companies(
    server_root: str,
    start_date: str,
    end_date: str,
    config: Dict[str, Any],
    max_workers: int = 128,
    checkpoint_every: int = 10000,
    resume_from: Optional[str] = None
) -> pd.DataFrame:
    """
    Main function to parse all companies from server archive.

    Args:
        server_root: Path to HTML archive (e.g., /mnt/data/stock)
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        config: Configuration dict
        max_workers: Number of parallel workers
        checkpoint_every: Save checkpoint every N files
        resume_from: Path to checkpoint file to resume from

    Returns:
        DataFrame with all snapshots
    """
    logger = get_logger()
    output_dir = Path(config['output']['processed_dir'])
    output_dir.mkdir(parents=True, exist_ok=True)

    # Find all files
    print(f"Scanning {server_root} for HTML files...")
    all_files = find_html_files(server_root, start_date, end_date)
    print(f"Found {len(all_files)} HTML files")

    # Resume from checkpoint if provided
    completed_files = set()
    all_results = []

    if resume_from and Path(resume_from).exists():
        checkpoint_df = pd.read_parquet(resume_from)
        completed_files = set(zip(checkpoint_df['date'], checkpoint_df['stock_code']))
        all_results = checkpoint_df.to_dict('records')
        print(f"Resumed from checkpoint: {len(all_results)} files already parsed")
        # Filter out completed
        all_files = [f for f in all_files if (f['date'], f['stock_code']) not in completed_files]
        print(f"Remaining files: {len(all_files)}")

    # Process in batches
    batch_size = max_workers * 100
    n_batches = (len(all_files) + batch_size - 1) // batch_size

    for batch_idx in range(n_batches):
        start = batch_idx * batch_size
        end = min(start + batch_size, len(all_files))
        batch_files = all_files[start:end]

        print(f"\nBatch {batch_idx + 1}/{n_batches} ({len(batch_files)} files)")

        # Parallel processing
        batch_results = []
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(parse_single_file, f): f for f in batch_files}

            for future in tqdm(as_completed(futures), total=len(futures), desc="Parsing"):
                result = future.result()
                if result:
                    batch_results.append(result)

        all_results.extend(batch_results)

        # Checkpoint
        if (batch_idx + 1) % max(1, checkpoint_every // batch_size) == 0 or batch_idx == n_batches - 1:
            df = pd.DataFrame(all_results)
            checkpoint_path = output_dir / f"checkpoint_batch_{batch_idx + 1}.parquet"
            df.to_parquet(checkpoint_path, index=False)
            print(f"Checkpoint saved: {checkpoint_path} ({len(df)} records)")

            # Save defect summary
            logger.export_summary_report(str(output_dir / "defects" / f"defect_summary_batch_{batch_idx + 1}.txt"))

        # Memory management
        if batch_idx % 5 == 0:
            gc.collect()

    # Final DataFrame
    final_df = pd.DataFrame(all_results)
    print(f"\nTotal parsed: {len(final_df)} snapshots for {final_df['stock_code'].nunique()} companies")

    # Save final
    final_path = output_dir / "snapshots.parquet"
    final_df.to_parquet(final_path, index=False)
    print(f"Final snapshots saved to {final_path}")

    return final_df


def load_snapshots_from_parquet(path: str) -> pd.DataFrame:
    """Load snapshots from parquet file."""
    return pd.read_parquet(path)


def save_snapshots_to_parquet(df: pd.DataFrame, path: str):
    """Save snapshots to parquet file."""
    df.to_parquet(path, index=False)


def get_company_list(snapshots: pd.DataFrame) -> pd.DataFrame:
    """Get unique companies with their sectors and date ranges."""
    return snapshots.groupby('stock_code').agg(
        company_name=('company_name', 'first'),
        sector=('sector', 'first'),
        first_date=('date', 'min'),
        last_date=('date', 'max'),
        n_snapshots=('date', 'count')
    ).reset_index().sort_values('stock_code')