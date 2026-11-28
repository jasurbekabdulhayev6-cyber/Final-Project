"""
Sector Statistics — Dispersion and correlation (Questions 2 & 3)
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional, List
from scipy import stats


def compute_sector_dispersion(
    sector_returns: pd.DataFrame,
    frequency: Literal["daily", "weekly", "monthly"] = "monthly",
    method: Literal["std", "iqr", "mad", "range"] = "std"
) -> pd.DataFrame:
    """
    Compute cross-sectional dispersion of sector returns over time (Question 2).

    Args:
        sector_returns: DataFrame with [date, sector, sector_return]
        frequency: Resampling frequency ("daily", "weekly", "monthly")
        method: Dispersion measure
                - "std": Standard deviation (default)
                - "iqr": Interquartile range
                - "mad": Median absolute deviation
                - "range": Max - Min

    Returns:
        DataFrame with [date, dispersion] — time series of dispersion
    """
    df = sector_returns.copy()
    df['date'] = pd.to_datetime(df['date'])

    # Resample to desired frequency
    if frequency != "daily":
        # Pivot to wide format for resampling
        wide = df.pivot(index='date', columns='sector', values='sector_return')
        freq_code = 'ME' if frequency[0].upper() == 'M' else frequency[0].upper()
        wide = wide.resample(freq_code).apply(lambda x: (1 + x).prod() - 1)
        # Stack back
        df = wide.stack().reset_index()
        df.columns = ['date', 'sector', 'sector_return']

    # Compute dispersion per date
    def dispersion_func(x):
        x = x.dropna()
        if len(x) < 2:
            return np.nan
        if method == "std":
            return x.std()
        elif method == "iqr":
            return x.quantile(0.75) - x.quantile(0.25)
        elif method == "mad":
            return np.median(np.abs(x - np.median(x)))
        elif method == "range":
            return x.max() - x.min()
        else:
            return x.std()

    dispersion = df.groupby('date')['sector_return'].apply(dispersion_func).reset_index()
    dispersion.columns = ['date', 'dispersion']
    return dispersion.sort_values('date').reset_index(drop=True)


def compute_cumulative_spread(
    sector_cumulative: pd.DataFrame,
    method: Literal["std", "iqr", "range"] = "std"
) -> pd.DataFrame:
    """
    Compute spread of cumulative returns across sectors (Question 2 - part 2).

    Args:
        sector_cumulative: DataFrame with [date, sector, cumulative_return]
        method: Spread measure

    Returns:
        DataFrame with [date, spread] — how much cumulative returns have fanned out
    """
    df = sector_cumulative.copy()
    df['date'] = pd.to_datetime(df['date'])

    def spread_func(x):
        x = x.dropna()
        if len(x) < 2:
            return np.nan
        if method == "std":
            return x.std()
        elif method == "iqr":
            return x.quantile(0.75) - x.quantile(0.25)
        elif method == "range":
            return x.max() - x.min()
        else:
            return x.std()

    spread = df.groupby('date')['cumulative_return'].apply(spread_func).reset_index()
    spread.columns = ['date', 'spread']
    return spread.sort_values('date').reset_index(drop=True)


def sectors_accounting_for_gap(
    sector_cumulative: pd.DataFrame,
    top_k: int = 3
) -> pd.DataFrame:
    """
    Identify which sectors account for most of the cumulative return gap (Question 2).

    Args:
        sector_cumulative: DataFrame with [date, sector, cumulative_return]
        top_k: Number of top/bottom sectors to identify

    Returns:
        DataFrame with [date, top_sectors, bottom_sectors, gap_contribution]
    """
    df = sector_cumulative.copy()
    df['date'] = pd.to_datetime(df['date'])

    results = []
    for date in df['date'].unique():
        day_data = df[df['date'] == date].sort_values('cumulative_return')
        if len(day_data) < top_k * 2:
            continue

        top = day_data.tail(top_k)
        bottom = day_data.head(top_k)

        top_sectors = top['sector'].tolist()
        bottom_sectors = bottom['sector'].tolist()
        gap = top['cumulative_return'].mean() - bottom['cumulative_return'].mean()
        total_spread = day_data['cumulative_return'].max() - day_data['cumulative_return'].min()
        contribution = gap / total_spread if total_spread > 0 else 0

        results.append({
            'date': date,
            'top_sectors': top_sectors,
            'bottom_sectors': bottom_sectors,
            'top_avg_return': top['cumulative_return'].mean(),
            'bottom_avg_return': bottom['cumulative_return'].mean(),
            'gap': gap,
            'gap_contribution_pct': contribution * 100
        })

    return pd.DataFrame(results)


def compute_sector_correlation(
    daily_returns: pd.DataFrame,
    frequency: Literal["daily", "weekly", "monthly"] = "daily",
    min_companies_per_sector: int = 3
) -> pd.DataFrame:
    """
    Compute correlation matrix of sector daily returns (Question 3).

    Args:
        daily_returns: Company-level daily returns with [date, stock_code, sector_used, daily_return]
        frequency: Resampling frequency
        min_companies_per_sector: Minimum companies for sector to be included

    Returns:
        Correlation matrix (sectors × sectors) for the full period
    """
    # Compute sector returns first
    from .returns import compute_sector_returns, ReturnConfig
    config = ReturnConfig()
    sector_returns = compute_sector_returns(daily_returns, config)

    # Filter sectors with enough companies
    sector_sizes = daily_returns.groupby(['date', 'sector_used'])['stock_code'].nunique().reset_index()
    avg_sector_size = sector_sizes.groupby('sector_used')['stock_code'].mean()
    valid_sectors = avg_sector_size[avg_sector_size >= min_companies_per_sector].index.tolist()

    sector_returns = sector_returns[sector_returns['sector'].isin(valid_sectors)]

    # Pivot to wide format
    wide = sector_returns.pivot(index='date', columns='sector', values='sector_return')

    # Resample if needed
    if frequency != "daily":
        freq_code = 'ME' if frequency[0].upper() == 'M' else frequency[0].upper()
        wide = wide.resample(freq_code).apply(lambda x: (1 + x).prod() - 1)

    # Compute correlation
    corr_matrix = wide.corr()

    return corr_matrix


def compute_rolling_sector_correlation(
    daily_returns: pd.DataFrame,
    window_days: int = 60,
    frequency: Literal["daily", "weekly", "monthly"] = "daily",
    min_companies_per_sector: int = 3
) -> pd.DataFrame:
    """
    Compute rolling correlation between sectors over time (Question 3 - how correlation changed).

    Returns:
        DataFrame with [date, sector_pair, correlation] for each rolling window
    """
    from .returns import compute_sector_returns, ReturnConfig
    config = ReturnConfig()
    sector_returns = compute_sector_returns(daily_returns, config)

    # Filter valid sectors
    sector_sizes = daily_returns.groupby(['date', 'sector_used'])['stock_code'].nunique().reset_index()
    avg_sector_size = sector_sizes.groupby('sector_used')['stock_code'].mean()
    valid_sectors = avg_sector_size[avg_sector_size >= min_companies_per_sector].index.tolist()
    sector_returns = sector_returns[sector_returns['sector'].isin(valid_sectors)]

    # Pivot
    wide = sector_returns.pivot(index='date', columns='sector', values='sector_return')
    wide.index = pd.to_datetime(wide.index)

    if frequency != "daily":
        freq_code = 'ME' if frequency[0].upper() == 'M' else frequency[0].upper()
        wide = wide.resample(freq_code).apply(lambda x: (1 + x).prod() - 1)

    sectors = wide.columns.tolist()
    results = []

    for i, sec1 in enumerate(sectors):
        for sec2 in sectors[i+1:]:
            # Rolling correlation
            rolling_corr = wide[sec1].rolling(window_days).corr(wide[sec2])
            for date, corr in rolling_corr.dropna().items():
                results.append({
                    'date': date,
                    'sector_1': sec1,
                    'sector_2': sec2,
                    'correlation': corr
                })

    return pd.DataFrame(results)


def correlation_on_extreme_days(
    daily_returns: pd.DataFrame,
    market_return: pd.DataFrame,
    extreme_threshold: float = 0.02,  # 2% market move
    min_companies_per_sector: int = 3
) -> pd.DataFrame:
    """
    Compare correlation on extreme market move days vs ordinary days (Question 3).

    Args:
        daily_returns: Company-level daily returns
        market_return: Overall market daily return [date, market_return]
        extreme_threshold: Threshold for "extreme" day (absolute market return)
        min_companies_per_sector: Minimum companies per sector

    Returns:
        DataFrame with [day_type, avg_correlation, n_days]
    """
    from .returns import compute_sector_returns, ReturnConfig
    config = ReturnConfig()
    sector_returns = compute_sector_returns(daily_returns, config)

    # Filter valid sectors
    sector_sizes = daily_returns.groupby(['date', 'sector_used'])['stock_code'].nunique().reset_index()
    avg_sector_size = sector_sizes.groupby('sector_used')['stock_code'].mean()
    valid_sectors = avg_sector_size[avg_sector_size >= min_companies_per_sector].index.tolist()
    sector_returns = sector_returns[sector_returns['sector'].isin(valid_sectors)]

    # Pivot
    wide = sector_returns.pivot(index='date', columns='sector', values='sector_return')
    wide.index = pd.to_datetime(wide.index)

    # Merge with market return
    if market_return is None:
        market = sector_returns.groupby('date', as_index=False)['sector_return'].mean().rename(columns={'sector_return': 'market_return'})
    else:
        market = market_return.copy()
    market['date'] = pd.to_datetime(market['date'])
    wide = wide.join(market.set_index('date')['market_return'], how='inner')

    # Classify days
    wide['day_type'] = np.where(
        wide['market_return'].abs() > extreme_threshold,
        'extreme',
        'ordinary'
    )

    # Compute average pairwise correlation for each day type
    sectors = [c for c in wide.columns if c not in ['market_return', 'day_type']]
    results = []

    for day_type in ['extreme', 'ordinary']:
        subset = wide[wide['day_type'] == day_type][sectors]
        if len(subset) < 10:
            continue

        corr_matrix = subset.corr()
        # Get upper triangle (pairwise correlations)
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        avg_corr = upper.stack().mean()
        n_pairs = upper.stack().count()

        results.append({
            'day_type': day_type,
            'avg_correlation': avg_corr,
            'n_days': len(subset),
            'n_pairs': n_pairs
        })

    return pd.DataFrame(results)