"""
Delisted Company Tracking

Companies that delist during the period silently drop out of data.
This creates survivorship bias. We must track them and include until their last date.
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from .defect_logger import get_logger


def track_delisted_companies(
    prices: pd.DataFrame,
    min_trading_days: int = 10,
    gap_threshold_days: int = 30
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Identify delisted companies and their last trading dates.

    Args:
        prices: DataFrame with [date, stock_code, close_price, ...]
        min_trading_days: Minimum days to consider a valid listing
        gap_threshold_days: Gap in days after which we consider delisted

    Returns:
        (prices_with_delist_flag, delisted_companies_info)
    """
    df = prices.sort_values(['stock_code', 'date']).copy()

    # For each company, find gaps in trading dates
    df['prev_date'] = df.groupby('stock_code')['date'].shift(1)
    df['date'] = pd.to_datetime(df['date'])
    df['prev_date'] = pd.to_datetime(df['prev_date'])
    df['gap_days'] = (df['date'] - df['prev_date']).dt.days

    # Mark potential delisting: large gap after a date
    df['potential_delist'] = df['gap_days'] > gap_threshold_days

    # Last trading date per company
    last_dates = df.groupby('stock_code').agg(
        last_date=('date', 'max'),
        first_date=('date', 'min'),
        n_days=('date', 'count'),
        max_gap=('gap_days', 'max')
    ).reset_index()

    # Identify delisted: companies whose last date is before the global max date
    global_max_date = df['date'].max()
    last_dates['is_delisted'] = last_dates['last_date'] < global_max_date
    last_dates['days_before_end'] = (global_max_date - last_dates['last_date']).dt.days

    # Filter to companies with sufficient history
    last_dates = last_dates[last_dates['n_days'] >= min_trading_days].copy()

    # Merge delist flag back to prices
    delisted_codes = last_dates[last_dates['is_delisted']]['stock_code'].tolist()
    df['is_delisted'] = df['stock_code'].isin(delisted_codes)

    # Log delisted companies
    logger = get_logger()
    for _, row in last_dates[last_dates['is_delisted']].iterrows():
        logger.log_delisted(
            date=row['last_date'].strftime('%Y-%m-%d'),
            stock_code=row['stock_code'],
            company_name="",  # Fill from caller
            last_date=row['last_date'].strftime('%Y-%m-%d')
        )

    # Return prices with delist flag and delisted company info
    prices_out = df.drop(columns=['prev_date', 'gap_days', 'potential_delist'])
    prices_out['date'] = prices_out['date'].dt.strftime('%Y-%m-%d')

    delisted_info = last_dates[last_dates['is_delisted']].copy()
    delisted_info['last_date'] = delisted_info['last_date'].dt.strftime('%Y-%m-%d')
    delisted_info['first_date'] = delisted_info['first_date'].dt.strftime('%Y-%m-%d')

    return prices_out, delisted_info


def get_survivorship_bias_note(delisted_info: pd.DataFrame, total_companies: int) -> str:
    """Generate a note about survivorship bias for the presentation."""
    n_delisted = len(delisted_info)
    if n_delisted == 0:
        return "No delisted companies detected in the period."

    return (
        f"Survivorship bias warning: {n_delisted} out of {total_companies} companies "
        f"({n_delisted/total_companies*100:.1f}%) delisted during the period. "
        f"These companies are included only until their last trading date. "
        f"Returns for delisted companies typically underperform, so overall market/sector "
        f"returns may be overstated. Average days before period end: "
        f"{delisted_info['days_before_end'].mean():.0f}."
    )