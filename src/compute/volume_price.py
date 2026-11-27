"""
Volume-Price Lead-Lag Analysis (Question 4)
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional
from scipy import stats
import warnings
warnings.filterwarnings('ignore')


def detect_volume_spikes(
    prices: pd.DataFrame,
    zscore_threshold: float = 3.0,
    min_volume: float = 1000,
    rolling_window: int = 60
) -> pd.DataFrame:
    """
    Detect volume spikes for each company (Question 4 - part 1).

    Args:
        prices: DataFrame with [date, stock_code, volume, close_price, ...]
        zscore_threshold: Z-score threshold for spike detection (default 3.0)
        min_volume: Minimum average volume to consider
        rolling_window: Window for computing rolling mean/std

    Returns:
        DataFrame with [date, stock_code, volume, avg_volume, std_volume, zscore, is_spike]
    """
    df = prices.sort_values(['stock_code', 'date']).copy()
    df['date'] = pd.to_datetime(df['date'])

    # Rolling mean and std of volume
    df['rolling_mean_vol'] = df.groupby('stock_code')['volume'].transform(
        lambda x: x.rolling(rolling_window, min_periods=10).mean()
    )
    df['rolling_std_vol'] = df.groupby('stock_code')['volume'].transform(
        lambda x: x.rolling(rolling_window, min_periods=10).std()
    )

    # Z-score
    df['volume_zscore'] = np.where(
        df['rolling_std_vol'] > 0,
        (df['volume'] - df['rolling_mean_vol']) / df['rolling_std_vol'],
        0
    )

    # Filter by minimum volume
    df['is_spike'] = (df['volume_zscore'] >= zscore_threshold) & (df['rolling_mean_vol'] >= min_volume)

    return df[['date', 'stock_code', 'volume', 'rolling_mean_vol', 'rolling_std_vol',
               'volume_zscore', 'is_spike']].copy()


def analyze_volume_price_lead_lag(
    prices: pd.DataFrame,
    max_lag: int = 5,
    zscore_threshold: float = 3.0
) -> pd.DataFrame:
    """
    Analyze whether volume spikes lead or lag price moves (Question 4).

    For each company, test if volume spikes precede or follow large price moves.

    Args:
        prices: DataFrame with [date, stock_code, volume, close_price, ...]
        max_lag: Maximum lag days to test (default 5)
        zscore_threshold: Volume spike threshold

    Returns:
        DataFrame with [stock_code, lead_lag_corr, optimal_lag, p_value, interpretation]
    """
    # Detect volume spikes
    spike_df = detect_volume_spikes(prices, zscore_threshold=zscore_threshold)

    # Compute daily returns
    price_df = prices.sort_values(['stock_code', 'date']).copy()
    price_df['date'] = pd.to_datetime(price_df['date'])
    price_df['daily_return'] = price_df.groupby('stock_code')['close_price'].pct_change()
    price_df['abs_return'] = price_df['daily_return'].abs()

    # Merge
    df = price_df.merge(spike_df[['date', 'stock_code', 'is_spike', 'volume_zscore']],
                        on=['date', 'stock_code'], how='left')
    df['is_spike'] = df['is_spike'].fillna(False)
    df['volume_zscore'] = df['volume_zscore'].fillna(0)

    results = []

    for code in df['stock_code'].unique():
        company = df[df['stock_code'] == code].dropna(subset=['daily_return']).copy()
        if len(company) < max_lag * 3:
            continue

        # Test correlation at each lag
        best_lag = 0
        best_corr = -1
        best_p = 1

        for lag in range(-max_lag, max_lag + 1):
            if lag < 0:
                # Volume leads: spike at t+lag, return at t
                x = company['is_spike'].shift(-lag)
                y = company['abs_return']
            elif lag > 0:
                # Volume lags: return at t-lag, spike at t
                x = company['abs_return'].shift(lag)
                y = company['is_spike'].astype(float)
            else:
                # Same day
                x = company['is_spike']
                y = company['abs_return']

            valid = x.notna() & y.notna()
            if valid.sum() < 20:
                continue

            try:
                corr, p_val = stats.pearsonr(x[valid], y[valid])
                if abs(corr) > abs(best_corr):
                    best_corr = corr
                    best_lag = lag
                    best_p = p_val
            except Exception:
                continue

        if best_lag < 0:
            interpretation = f"Volume LEADS price by {abs(best_lag)} days"
        elif best_lag > 0:
            interpretation = f"Volume LAGS price by {best_lag} days"
        else:
            interpretation = "Volume and price move TOGETHER"

        results.append({
            'stock_code': code,
            'lead_lag_corr': best_corr,
            'optimal_lag': best_lag,
            'p_value': best_p,
            'significant': best_p < 0.05,
            'interpretation': interpretation
        })

    return pd.DataFrame(results)


def volume_spike_return_analysis(
    prices: pd.DataFrame,
    zscore_threshold: float = 3.0,
    forward_days: int = 5
) -> pd.DataFrame:
    """
    Analyze returns following volume spikes (Question 4 - do spikes predict returns?).

    Args:
        prices: DataFrame with [date, stock_code, volume, close_price, ...]
        zscore_threshold: Volume spike threshold
        forward_days: Days to look forward for returns

    Returns:
        DataFrame with [stock_code, avg_return_post_spike, hit_rate, t_stat, p_value]
    """
    spike_df = detect_volume_spikes(prices, zscore_threshold=zscore_threshold)

    price_df = prices.sort_values(['stock_code', 'date']).copy()
    price_df['date'] = pd.to_datetime(price_df['date'])
    price_df['daily_return'] = price_df.groupby('stock_code')['close_price'].pct_change()

    # Get spike dates
    spikes = spike_df[spike_df['is_spike']][['date', 'stock_code']].copy()

    results = []

    for code in spikes['stock_code'].unique():
        company_spikes = spikes[spikes['stock_code'] == code]
        company_prices = price_df[price_df['stock_code'] == code].set_index('date')

        forward_returns = []
        for _, spike in company_spikes.iterrows():
            spike_date = spike['date']
            # Get forward returns
            future = company_prices.loc[spike_date:]
            if len(future) > forward_days:
                # Cumulative return over forward_days
                cum_ret = (1 + future['daily_return'].iloc[1:forward_days+1]).prod() - 1
                forward_returns.append(cum_ret)

        if len(forward_returns) >= 3:
            avg_ret = np.mean(forward_returns)
            hit_rate = sum(r > 0 for r in forward_returns) / len(forward_returns)
            try:
                t_stat, p_val = stats.ttest_1samp(forward_returns, 0)
            except Exception:
                t_stat, p_val = 0, 1

            results.append({
                'stock_code': code,
                'n_spikes': len(forward_returns),
                'avg_return_post_spike': avg_ret,
                'hit_rate': hit_rate,
                't_stat': t_stat,
                'p_value': p_val,
                'significant': p_val < 0.05
            })

    return pd.DataFrame(results)


def volume_price_cross_correlation(
    prices: pd.DataFrame,
    max_lag: int = 10
) -> pd.DataFrame:
    """
    Compute cross-correlation between volume and absolute returns at sector level.

    Args:
        prices: DataFrame with [date, stock_code, volume, close_price, sector]
        max_lag: Maximum lag

    Returns:
        DataFrame with [sector, lag, correlation]
    """
    df = prices.copy()
    df['date'] = pd.to_datetime(df['date'])
    df['daily_return'] = df.groupby('stock_code')['close_price'].pct_change()
    df['abs_return'] = df['daily_return'].abs()

    # Sector-level daily volume and abs_return
    sector_daily = df.groupby(['date', 'sector']).agg(
        total_volume=('volume', 'sum'),
        avg_abs_return=('abs_return', 'mean')
    ).reset_index()

    results = []

    for sector in sector_daily['sector'].unique():
        sec = sector_daily[sector_daily['sector'] == sector].sort_values('date')
        if len(sec) < max_lag * 3:
            continue

        vol = sec['total_volume'].values
        ret = sec['avg_abs_return'].values

        for lag in range(-max_lag, max_lag + 1):
            if lag < 0:
                x = vol[-lag:]
                y = ret[:lag]
            elif lag > 0:
                x = vol[:-lag]
                y = ret[lag:]
            else:
                x = vol
                y = ret

            if len(x) < 20:
                continue

            try:
                corr = np.corrcoef(x, y)[0, 1]
                results.append({
                    'sector': sector,
                    'lag': lag,
                    'correlation': corr
                })
            except Exception:
                continue

    return pd.DataFrame(results)