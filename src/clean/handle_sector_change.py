"""
Sector Reclassification Tracking

Companies can change sectors during the period (e.g., restructuring, reclassification).
We track these changes and decide whether to use sector-on-date or fixed-last-sector.
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from .defect_logger import get_logger


def track_sector_changes(
    snapshots: pd.DataFrame,
    method: str = "sector_on_date"  # "sector_on_date" or "fixed_last_sector"
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Track sector changes for each company over time.

    Args:
        snapshots: DataFrame with [date, stock_code, company_name, sector, ...]
        method: How to handle sector changes
                - "sector_on_date": Use sector as of each date (default, recommended)
                - "fixed_last_sector": Use the last known sector for all dates

    Returns:
        (snapshots_with_sector_method, sector_changes_log)
    """
    df = snapshots.sort_values(['stock_code', 'date']).copy()

    # Detect sector changes
    df['prev_sector'] = df.groupby('stock_code')['sector'].shift(1)
    df['sector_changed'] = df['sector'] != df['prev_sector']

    # First record for each company is not a "change"
    first_dates = df.groupby('stock_code')['date'].transform('min')
    df.loc[df['date'] == first_dates, 'sector_changed'] = False

    # Log sector changes
    logger = get_logger()
    changes = df[df['sector_changed']].copy()

    for _, row in changes.iterrows():
        logger.log_sector_change(
            date=row['date'],
            stock_code=row['stock_code'],
            company_name=row.get('company_name', ''),
            old_sector=row['prev_sector'],
            new_sector=row['sector']
        )

    # Apply sector method
    if method == "fixed_last_sector":
        # Use last known sector for all dates
        last_sector = df.groupby('stock_code')['sector'].transform('last')
        df['sector_used'] = last_sector
    else:
        # Default: use sector on each date
        df['sector_used'] = df['sector']

    # Clean up
    df = df.drop(columns=['prev_sector', 'sector_changed'])

    # Prepare changes log
    changes_log = changes[['date', 'stock_code', 'company_name', 'prev_sector', 'sector']].copy()
    changes_log.columns = ['date', 'stock_code', 'company_name', 'old_sector', 'new_sector']

    return df, changes_log


def get_sector_change_summary(changes_log: pd.DataFrame) -> pd.DataFrame:
    """Summarize sector changes by sector."""
    if changes_log.empty:
        return pd.DataFrame()

    # Count changes from/to each sector
    from_counts = changes_log.groupby('old_sector').size().reset_index(name='n_companies_left')
    to_counts = changes_log.groupby('new_sector').size().reset_index(name='n_companies_joined')

    summary = pd.merge(from_counts, to_counts, left_on='old_sector', right_on='new_sector', how='outer')
    summary['sector'] = summary['old_sector'].fillna(summary['new_sector'])
    summary = summary[['sector', 'n_companies_left', 'n_companies_joined']].fillna(0)
    summary['net_change'] = summary['n_companies_joined'] - summary['n_companies_left']

    return summary.sort_values('net_change', ascending=False)


def apply_sector_method_to_returns(
    returns_df: pd.DataFrame,
    snapshots: pd.DataFrame,
    method: str = "sector_on_date"
) -> pd.DataFrame:
    """
    Apply sector classification method to returns DataFrame.

    Args:
        returns_df: DataFrame with [date, stock_code, return, ...]
        snapshots: DataFrame with sector info [date, stock_code, sector, sector_used]
        method: "sector_on_date" or "fixed_last_sector"

    Returns:
        returns_df with sector_used column
    """
    # Merge sector info
    sector_info = snapshots[['date', 'stock_code', 'sector_used']].drop_duplicates()
    merged = returns_df.merge(sector_info, on=['date', 'stock_code'], how='left')
    return merged