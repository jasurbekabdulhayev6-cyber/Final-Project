"""
Return Calculations — Core module for Questions 1-4 and sector-level analysis.

Definitions (from Definition Note template):
- Return type: arithmetic (pct_change) or log (log diff). Arithmetic compounds by product.
- Weighting: cap-weighted (previous day market cap) or equal-weighted.
- Companies excluded: daily return outside ±50% (splits), delisted companies (until last day).
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ReturnConfig:
    """Configuration for return calculations."""
    return_type: Literal["arithmetic", "log"] = "arithmetic"
    weighting: Literal["cap_weighted", "equal_weighted"] = "cap_weighted"
    split_threshold: float = 0.50  # ±50%
    min_market_cap: float = 10.0   # 100mn KRW


def compute_daily_returns(
    prices: pd.DataFrame,
    config: Optional[ReturnConfig] = None
) -> pd.DataFrame:
    """
    Compute daily returns for each company.

    Args:
        prices: DataFrame with [date, stock_code, close_price, market_cap_100mn, sector_used]
        config: ReturnConfig object

    Returns:
        DataFrame with [date, stock_code, company_name, sector_used, daily_return, weight]
    """
    if config is None:
        config = ReturnConfig()

    df = prices.sort_values(['stock_code', 'date']).copy()
    df['date'] = pd.to_datetime(df['date'])

    # Compute returns
    if config.return_type == "arithmetic":
        df['daily_return'] = df.groupby('stock_code')['close_price'].pct_change()
    else:
        df['log_close'] = np.log(df['close_price'])
        df['daily_return'] = df.groupby('stock_code')['log_close'].diff()

    # Weight: previous day's market cap (for cap-weighted)
    if config.weighting == "cap_weighted":
        df['weight'] = df.groupby('stock_code')['market_cap_100mn'].shift(1)
        # Fill first weight with first available market cap
        first_weights = df.groupby('stock_code')['market_cap_100mn'].transform('first')
        df['weight'] = df['weight'].fillna(first_weights)
    else:
        df['weight'] = 1.0

    # Filter split-like returns
    split_mask = df['daily_return'].abs() <= config.split_threshold
    df = df[split_mask].copy()

    # Filter by minimum market cap
    if 'market_cap_100mn' in df.columns:
        df = df[df['market_cap_100mn'] >= config.min_market_cap].copy()

    # Drop rows with missing returns or weights
    df = df.dropna(subset=['daily_return', 'weight', 'sector_used'])

    return df[['date', 'stock_code', 'company_name', 'sector_used', 'daily_return', 'weight', 'market_cap_100mn']]


def compute_sector_returns(
    daily_returns: pd.DataFrame,
    config: Optional[ReturnConfig] = None
) -> pd.DataFrame:
    """
    Compute sector-level daily returns (cap-weighted or equal-weighted).

    Args:
        daily_returns: Output from compute_daily_returns
        config: ReturnConfig

    Returns:
        DataFrame with [date, sector, sector_return] — daily sector returns
    """
    if config is None:
        config = ReturnConfig()

    # Sector return = weighted average of company returns
    if config.weighting == "cap_weighted":
        sector_daily = (
            daily_returns.groupby(['date', 'sector_used'])
            .apply(lambda g: (g['daily_return'] * g['weight']).sum() / g['weight'].sum())
            .reset_index()
        )
    else:
        sector_daily = (
            daily_returns.groupby(['date', 'sector_used'])['daily_return']
            .mean()
            .reset_index()
        )

    if isinstance(sector_daily, pd.Series):
        sector_daily = sector_daily.reset_index(name='sector_return')
    elif 'sector_return' not in sector_daily.columns:
        val_col = sector_daily.columns[-1]
        sector_daily = sector_daily.rename(columns={val_col: 'sector_return'})
    keep_cols = [c for c in ['date', 'sector', 'sector_return'] if c in sector_daily.columns]
    if len(keep_cols) == 3:
        sector_daily = sector_daily[keep_cols]
    if 'sector' not in sector_daily.columns and 'sector_used' in sector_daily.columns:
        sector_daily = sector_daily.rename(columns={'sector_used': 'sector'})
    return sector_daily.sort_values(['sector', 'date']).reset_index(drop=True)


def compute_cumulative_returns(
    sector_returns: pd.DataFrame,
    base_value: float = 1.0
) -> pd.DataFrame:
    """
    Compute cumulative returns from daily sector returns.

    Args:
        sector_returns: DataFrame with [date, sector, sector_return]
        base_value: Starting value (default 1.0)

    Returns:
        DataFrame with [date, sector, cumulative_return] where cumulative_return = (1+r1)...(1+rn) - 1
    """
    df = sector_returns.sort_values(['sector', 'date']).copy()
    df['cumulative_return'] = df.groupby('sector')['sector_return'].transform(
        lambda x: (1 + x).cumprod() - 1 + base_value
    ) - base_value
    return df


def compute_company_cumulative_returns(
    daily_returns: pd.DataFrame,
    base_value: float = 1.0
) -> pd.DataFrame:
    """Compute cumulative returns for each company."""
    df = daily_returns.sort_values(['stock_code', 'date']).copy()
    df['cumulative_return'] = df.groupby('stock_code')['daily_return'].transform(
        lambda x: (1 + x).cumprod() - 1 + base_value
    ) - base_value
    return df


def compute_ranking_changes(
    prices: pd.DataFrame,
    start_date: str,
    end_date: str,
    top_n: int = 30,
    market_cap_col: str = 'market_cap_100mn'
) -> Tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Compute market-cap ranking changes over the period (Question 1).

    Args:
        prices: DataFrame with [date, stock_code, company_name, sector_used, market_cap_100mn]
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        top_n: Number of top companies to track
        market_cap_col: Market cap column name

    Returns:
        (start_ranking, end_ranking, summary_dict)
        start_ranking: Top N at start with rank, market cap, sector
        end_ranking: Top N at end with rank, market cap, sector
        summary_dict: Statistics about ranking changes
    """
    df = prices.copy()
    df['date'] = pd.to_datetime(df['date'])

    # Get start and end snapshots
    avail_dates = sorted(df['date'].dropna().unique())
    s_ts = min(avail_dates, key=lambda d: abs(pd.Timestamp(d) - pd.Timestamp(start_date)))
    e_ts = min(avail_dates, key=lambda d: abs(pd.Timestamp(d) - pd.Timestamp(end_date)))
    start_df = df[df['date'] == s_ts].copy()
    end_df = df[df['date'] == e_ts].copy()

    if start_df.empty or end_df.empty:
        raise ValueError(f"No data for start_date={start_date} or end_date={end_date}")

    # Rank by market cap
    start_df = start_df.sort_values(market_cap_col, ascending=False).reset_index(drop=True)
    start_df['rank_start'] = range(1, len(start_df) + 1)
    start_top = start_df.head(top_n)[['stock_code', 'company_name', 'sector_used', market_cap_col, 'rank_start']].copy()

    end_df = end_df.sort_values(market_cap_col, ascending=False).reset_index(drop=True)
    end_df['rank_end'] = range(1, len(end_df) + 1)
    end_top = end_df.head(top_n)[['stock_code', 'company_name', 'sector_used', market_cap_col, 'rank_end']].copy()

    # Merge to see rank changes
    merged = start_top.merge(
        end_top[['stock_code', 'rank_end', 'sector_used', market_cap_col]],
        on='stock_code',
        how='outer',
        suffixes=('_start', '_end')
    )

    # Companies that stayed in top N
    stayed = merged.dropna(subset=['rank_start', 'rank_end'])
    stayed['rank_change'] = stayed['rank_end'] - stayed['rank_start']

    # Newcomers (in end top N but not in start top N)
    newcomers = merged[merged['rank_start'].isna()].copy()
    cname_end = 'company_name_end' if 'company_name_end' in newcomers.columns else 'company_name'
    newcomers = newcomers[['stock_code', cname_end, 'sector_used_end', market_cap_col + '_end', 'rank_end']]
    newcomers.columns = ['stock_code', 'company_name', 'sector', 'market_cap_100mn', 'rank']

    # Dropouts (in start top N but not in end top N)
    dropouts = merged[merged['rank_end'].isna()].copy()
    cname_start = 'company_name_start' if 'company_name_start' in dropouts.columns else 'company_name'
    dropouts = dropouts[['stock_code', cname_start, 'sector_used_start', market_cap_col + '_start', 'rank_start']]
    dropouts.columns = ['stock_code', 'company_name', 'sector', 'market_cap_100mn', 'rank']

    # Sector breakdown of rank moves
    sector_moves = stayed.groupby('sector_used_start').agg(
        n_companies=('stock_code', 'count'),
        avg_rank_change=('rank_change', 'mean'),
        max_up=('rank_change', 'min'),  # Negative = moved up
        max_down=('rank_change', 'max'),
    ).reset_index()

    summary = {
        'n_stayed_in_top': len(stayed),
        'n_newcomers': len(newcomers),
        'n_dropouts': len(dropouts),
        'avg_rank_change': stayed['rank_change'].mean() if len(stayed) > 0 else 0,
        'median_rank_change': stayed['rank_change'].median() if len(stayed) > 0 else 0,
        'sector_moves': sector_moves.to_dict('records'),
        'newcomers_sectors': newcomers['sector'].value_counts().to_dict() if len(newcomers) > 0 else {},
        'dropouts_sectors': dropouts['sector'].value_counts().to_dict() if len(dropouts) > 0 else {},
    }

    return start_top, end_top, summary


def compute_market_return(
    daily_returns: pd.DataFrame,
    config: Optional[ReturnConfig] = None
) -> pd.DataFrame:
    """Compute overall market return (cap-weighted across all companies)."""
    if config is None:
        config = ReturnConfig()

    if config.weighting == "cap_weighted":
        market_daily = (
            daily_returns.groupby('date')
            .apply(lambda g: (g['daily_return'] * g['weight']).sum() / g['weight'].sum())
            .reset_index(name='market_return')
        )
    else:
        market_daily = (
            daily_returns.groupby('date')['daily_return']
            .mean()
            .reset_index(name='market_return')
        )
    return market_daily