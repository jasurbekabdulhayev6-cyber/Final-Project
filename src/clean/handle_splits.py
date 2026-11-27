"""
Stock Split Detection and Adjustment

Stock splits and reverse splits cause extreme daily returns (e.g., -50% for 2:1 split).
These must be detected and prices adjusted retroactively for correct return calculations.
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Optional
from .defect_logger import get_logger


def detect_splits(
    prices: pd.DataFrame,
    split_threshold: float = 0.50,
    min_price: float = 100  # Minimum price to consider (avoid penny stock noise)
) -> pd.DataFrame:
    """
    Detect stock splits and reverse splits from daily returns.

    Args:
        prices: DataFrame with columns [date, stock_code, close_price, ...]
        split_threshold: Daily return magnitude threshold (0.50 = 50%)
        min_price: Minimum price to consider for split detection

    Returns:
        DataFrame with detected splits: [date, stock_code, split_ratio, split_type, raw_return]
    """
    df = prices.sort_values(['stock_code', 'date']).copy()
    df['prev_close'] = df.groupby('stock_code')['close_price'].shift(1)
    df['daily_return'] = (df['close_price'] - df['prev_close']) / df['prev_close']

    # Detect extreme moves
    splits = df[
        (df['daily_return'].abs() > split_threshold) &
        (df['prev_close'] > min_price) &
        (df['close_price'] > 0)
    ].copy()

    if splits.empty:
        return pd.DataFrame(columns=['date', 'stock_code', 'split_ratio', 'split_type', 'raw_return'])

    # Determine split ratio from price change
    # For a 2:1 split, price halves -> return = -0.5, ratio = 2.0
    # For a 1:2 reverse split, price doubles -> return = 1.0, ratio = 0.5
    splits['price_ratio'] = splits['prev_close'] / splits['close_price']
    splits['split_ratio'] = splits['price_ratio'].round(2)  # Round to nearest reasonable ratio
    splits['split_type'] = np.where(splits['daily_return'] < 0, 'split', 'reverse_split')

    # Filter to common split ratios (2:1, 3:1, 4:1, 5:1, 1:2, 1:3, 1:4, 1:5, 1:10)
    common_ratios = [0.1, 0.2, 0.25, 0.33, 0.5, 2.0, 3.0, 4.0, 5.0, 10.0]
    splits['is_common_ratio'] = splits['split_ratio'].apply(
        lambda r: any(abs(r - cr) / cr < 0.1 for cr in common_ratios)
    )

    # Keep only plausible splits
    splits = splits[splits['is_common_ratio']].copy()

    return splits[['date', 'stock_code', 'split_ratio', 'split_type', 'daily_return']].rename(
        columns={'daily_return': 'raw_return'}
    )


def adjust_prices_for_splits(
    prices: pd.DataFrame,
    splits: pd.DataFrame,
    price_col: str = 'close_price'
) -> pd.DataFrame:
    """
    Adjust historical prices for stock splits retroactively.

    For each split, all prices BEFORE the split date are divided by the split ratio.
    This ensures returns are calculated correctly across split boundaries.

    Args:
        prices: DataFrame with [date, stock_code, close_price, ...]
        splits: DataFrame from detect_splits with [date, stock_code, split_ratio, split_type]
        price_col: Column name for price to adjust

    Returns:
        DataFrame with adjusted price column added (f'{price_col}_adj')
    """
    if splits.empty:
        prices[f'{price_col}_adj'] = prices[price_col]
        return prices

    df = prices.sort_values(['stock_code', 'date']).copy()
    adj_col = f'{price_col}_adj'
    df[adj_col] = df[price_col]

    logger = get_logger()

    for _, split in splits.iterrows():
        code = split['stock_code']
        split_date = split['date']
        ratio = split['split_ratio']
        split_type = split['split_type']

        # Adjust all prices BEFORE the split date
        mask = (df['stock_code'] == code) & (df['date'] < split_date)
        df.loc[mask, adj_col] = df.loc[mask, adj_col] / ratio

        # Log the adjustment
        logger.log_stock_split(
            date=split_date,
            stock_code=code,
            company_name="",  # Will be filled by caller if needed
            raw_return=split['raw_return'],
            adjusted=True
        )

    return df


def detect_and_adjust_splits(
    prices: pd.DataFrame,
    split_threshold: float = 0.50,
    price_col: str = 'close_price',
    min_price: float = 100
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Convenience function: detect splits and adjust prices in one call.

    Returns:
        (adjusted_prices, detected_splits)
    """
    splits = detect_splits(prices, split_threshold, min_price)
    adjusted = adjust_prices_for_splits(prices, splits, price_col)
    return adjusted, splits


def adjust_volume_for_splits(
    prices: pd.DataFrame,
    splits: pd.DataFrame,
    volume_col: str = 'volume'
) -> pd.DataFrame:
    """
    Adjust volume for stock splits (volume multiplies by split ratio).

    For a 2:1 split, volume doubles on split day and after.
    We adjust volume BEFORE the split date (divide by ratio).
    """
    if splits.empty or volume_col not in prices.columns:
        prices[f'{volume_col}_adj'] = prices.get(volume_col, np.nan)
        return prices

    df = prices.sort_values(['stock_code', 'date']).copy()
    adj_col = f'{volume_col}_adj'
    df[adj_col] = df[volume_col]

    for _, split in splits.iterrows():
        code = split['stock_code']
        split_date = split['date']
        ratio = split['split_ratio']

        # Adjust volume BEFORE split date
        mask = (df['stock_code'] == code) & (df['date'] < split_date)
        df.loc[mask, adj_col] = df.loc[mask, adj_col] / ratio

    return df