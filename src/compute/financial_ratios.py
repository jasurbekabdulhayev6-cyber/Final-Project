"""
Financial Ratios Analysis — Margin vs Return, Debt vs Volatility, PBR<1 (Questions 7, 8, 9)
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional
from scipy import stats
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')


@dataclass
class FinancialConfig:
    """Configuration for financial ratio analysis."""
    min_observations: int = 10  # Minimum data points for regression
    pbr_threshold: float = 1.0
    margin_col: str = 'operating_margin'  # Operating profit margin
    debt_col: str = 'debt_ratio'  # Debt to equity or debt to assets
    return_horizon: int = 252  # 1-year forward return (trading days)


def prepare_financial_panel(
    snapshots: pd.DataFrame,
    daily_returns: pd.DataFrame,
    forward_days: int = 252
) -> pd.DataFrame:
    """
    Merge financial snapshots with forward returns for panel analysis.

    Args:
        snapshots: Company financial snapshots [date, stock_code, company_name, sector,
                  revenue, operating_profit, operating_margin, roe, debt_ratio, eps, bps, ...]
        daily_returns: Daily returns [date, stock_code, daily_return, sector_used]
        forward_days: Days to look forward for returns

    Returns:
        Panel DataFrame with financials at date t and forward return at t+forward_days
    """
    # Compute cumulative forward returns
    returns_sorted = daily_returns.sort_values(['stock_code', 'date']).copy()
    returns_sorted['date'] = pd.to_datetime(returns_sorted['date'])

    # Forward cumulative return
    returns_sorted['forward_return'] = returns_sorted.groupby('stock_code')['daily_return'].transform(
        lambda x: (1 + x).rolling(forward_days + 1, min_periods=forward_days//2).apply(
            lambda w: w.prod() - 1 if len(w) >= forward_days//2 else np.nan
        ).shift(-forward_days)
    )

    # Keep only snapshot dates (financial data dates)
    snapshots['date'] = pd.to_datetime(snapshots['date'])
    snapshot_dates = snapshots['date'].unique()

    # Merge: for each snapshot date, get the forward return starting from that date
    panel = snapshots.merge(
        returns_sorted[['date', 'stock_code', 'forward_return']],
        on=['date', 'stock_code'],
        how='left'
    )

    # Also compute contemporaneous volatility (next 60 days)
    returns_sorted['forward_vol'] = returns_sorted.groupby('stock_code')['daily_return'].transform(
        lambda x: x.rolling(60, min_periods=20).std().shift(-60) * np.sqrt(252)
    )

    panel = panel.merge(
        returns_sorted[['date', 'stock_code', 'forward_vol']],
        on=['date', 'stock_code'],
        how='left'
    )

    return panel


def analyze_margin_vs_return(
    panel: pd.DataFrame,
    config: Optional[FinancialConfig] = None,
    sector_col: str = 'sector'
) -> pd.DataFrame:
    """
    Analyze relationship between operating margin and forward returns (Question 7).

    Args:
        panel: Panel from prepare_financial_panel with margin and forward_return
        config: FinancialConfig
        sector_col: Sector column name

    Returns:
        DataFrame with regression results by sector and overall
    """
    if config is None:
        config = FinancialConfig()

    df = panel.dropna(subset=['operating_margin', 'forward_return']).copy()

    if len(df) < config.min_observations:
        return pd.DataFrame()

    results = []

    # Overall regression
    x = df['operating_margin'].values
    y = df['forward_return'].values

    if len(x) > config.min_observations:
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        results.append({
            'sector': 'ALL',
            'n_obs': len(df),
            'slope': slope,
            'intercept': intercept,
            'r_squared': r_value**2,
            'p_value': p_value,
            'std_err': std_err,
            'mean_margin': x.mean(),
            'mean_return': y.mean()
        })

    # By sector
    for sector in df[sector_col].unique():
        sec_df = df[df[sector_col] == sector].dropna(subset=['operating_margin', 'forward_return'])
        if len(sec_df) < config.min_observations:
            continue

        x = sec_df['operating_margin'].values
        y = sec_df['forward_return'].values

        try:
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
            results.append({
                'sector': sector,
                'n_obs': len(sec_df),
                'slope': slope,
                'intercept': intercept,
                'r_squared': r_value**2,
                'p_value': p_value,
                'std_err': std_err,
                'mean_margin': x.mean(),
                'mean_return': y.mean()
            })
        except Exception:
            continue

    return pd.DataFrame(results)


def analyze_debt_vs_volatility(
    panel: pd.DataFrame,
    config: Optional[FinancialConfig] = None,
    sector_col: str = 'sector'
) -> pd.DataFrame:
    """
    Analyze relationship between debt ratio and forward volatility (Question 8).

    Args:
        panel: Panel with debt_ratio and forward_vol
        config: FinancialConfig
        sector_col: Sector column name

    Returns:
        DataFrame with regression results by sector
    """
    if config is None:
        config = FinancialConfig()

    df = panel.dropna(subset=['debt_ratio', 'forward_vol']).copy()

    if len(df) < config.min_observations:
        return pd.DataFrame()

    results = []

    # Overall
    x = df['debt_ratio'].values
    y = df['forward_vol'].values

    if len(x) > config.min_observations:
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        results.append({
            'sector': 'ALL',
            'n_obs': len(df),
            'slope': slope,
            'intercept': intercept,
            'r_squared': r_value**2,
            'p_value': p_value,
            'std_err': std_err,
            'mean_debt': x.mean(),
            'mean_vol': y.mean()
        })

    # By sector
    for sector in df[sector_col].unique():
        sec_df = df[df[sector_col] == sector].dropna(subset=['debt_ratio', 'forward_vol'])
        if len(sec_df) < config.min_observations:
            continue

        x = sec_df['debt_ratio'].values
        y = sec_df['forward_vol'].values

        try:
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
            results.append({
                'sector': sector,
                'n_obs': len(sec_df),
                'slope': slope,
                'intercept': intercept,
                'r_squared': r_value**2,
                'p_value': p_value,
                'std_err': std_err,
                'mean_debt': x.mean(),
                'mean_vol': y.mean()
            })
        except Exception:
            continue

    return pd.DataFrame(results)


def analyze_pbr_under1(
    panel: pd.DataFrame,
    config: Optional[FinancialConfig] = None,
    sector_col: str = 'sector'
) -> pd.DataFrame:
    """
    Analyze outcomes for companies with PBR < 1 (Question 9).

    PBR = Price to Book Ratio = Market Cap / Book Value
    If PBR < 1, market values company below its book value.

    Args:
        panel: Panel with market_cap_100mn, bps (book value per share), shares_outstanding or
               compute from market_cap / (bps * shares)
        config: FinancialConfig
        sector_col: Sector column name

    Returns:
        DataFrame with PBR<1 company outcomes by sector
    """
    if config is None:
        config = FinancialConfig()

    df = panel.copy()

    # Compute PBR if not present
    if 'pbr' not in df.columns:
        if 'market_cap_100mn' in df.columns and 'bps' in df.columns:
            # Need shares outstanding - approximate from market cap and price
            if 'close_price' in df.columns and 'shares_outstanding' not in df.columns:
                df['shares_outstanding'] = (df['market_cap_100mn'] * 1e8) / df['close_price']
            if 'shares_outstanding' in df.columns:
                df['book_value'] = df['bps'] * df['shares_outstanding']
                df['pbr'] = (df['market_cap_100mn'] * 1e8) / df['book_value']

    if 'pbr' not in df.columns:
        return pd.DataFrame()

    df = df.dropna(subset=['pbr', 'forward_return']).copy()

    # Flag PBR < 1
    df['pbr_under1'] = df['pbr'] < config.pbr_threshold

    results = []

    # Overall comparison
    for pbr_flag in [True, False]:
        subset = df[df['pbr_under1'] == pbr_flag]
        if len(subset) < config.min_observations:
            continue

        results.append({
            'sector': 'ALL',
            'pbr_under1': pbr_flag,
            'n_companies': subset['stock_code'].nunique(),
            'n_obs': len(subset),
            'mean_pbr': subset['pbr'].mean(),
            'median_pbr': subset['pbr'].median(),
            'mean_forward_return': subset['forward_return'].mean(),
            'median_forward_return': subset['forward_return'].median(),
            'std_forward_return': subset['forward_return'].std(),
            'positive_return_rate': (subset['forward_return'] > 0).mean(),
            'mean_debt_ratio': subset['debt_ratio'].mean() if 'debt_ratio' in subset.columns else np.nan,
            'mean_operating_margin': subset['operating_margin'].mean() if 'operating_margin' in subset.columns else np.nan,
        })

    # By sector
    for sector in df[sector_col].unique():
        sec_df = df[df[sector_col] == sector]

        for pbr_flag in [True, False]:
            subset = sec_df[sec_df['pbr_under1'] == pbr_flag]
            if len(subset) < config.min_observations:
                continue

            results.append({
                'sector': sector,
                'pbr_under1': pbr_flag,
                'n_companies': subset['stock_code'].nunique(),
                'n_obs': len(subset),
                'mean_pbr': subset['pbr'].mean(),
                'median_pbr': subset['pbr'].median(),
                'mean_forward_return': subset['forward_return'].mean(),
                'median_forward_return': subset['forward_return'].median(),
                'std_forward_return': subset['forward_return'].std(),
                'positive_return_rate': (subset['forward_return'] > 0).mean(),
                'mean_debt_ratio': subset['debt_ratio'].mean() if 'debt_ratio' in subset.columns else np.nan,
                'mean_operating_margin': subset['operating_margin'].mean() if 'operating_margin' in subset.columns else np.nan,
            })

    return pd.DataFrame(results)


def pbr_under1_deep_dive(
    panel: pd.DataFrame,
    config: Optional[FinancialConfig] = None,
    top_n: int = 20
) -> pd.DataFrame:
    """
    Detailed analysis of PBR<1 companies - which recovered, which didn't.

    Returns:
        DataFrame with individual company outcomes
    """
    if config is None:
        config = FinancialConfig()

    df = panel.copy()

    if 'pbr' not in df.columns:
        return pd.DataFrame()

    pbr_under1 = df[(df['pbr'] < config.pbr_threshold) & df['forward_return'].notna()].copy()

    if pbr_under1.empty:
        return pd.DataFrame()

    # For each company, get latest PBR<1 observation and its forward return
    company_outcomes = pbr_under1.sort_values('date').groupby('stock_code').last().reset_index()

    company_outcomes = company_outcomes[[
        'stock_code', 'company_name', 'sector', 'date', 'pbr',
        'forward_return', 'debt_ratio', 'operating_margin', 'roe',
        'market_cap_100mn', 'close_price', 'bps'
    ]].copy()

    company_outcomes['outcome'] = company_outcomes['forward_return'].apply(
        lambda x: 'POSITIVE' if x > 0 else 'NEGATIVE'
    )

    return company_outcomes.sort_values('forward_return', ascending=False).head(top_n)


def financial_ratio_cross_section(
    panel: pd.DataFrame,
    date: str,
    ratios: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Cross-sectional regression at a single date: returns ~ financial ratios.

    Args:
        panel: Full panel
        date: Date for cross-section
        ratios: List of ratio columns to include

    Returns:
        Regression results DataFrame
    """
    if ratios is None:
        ratios = ['operating_margin', 'debt_ratio', 'roe', 'pbr']

    df = panel[panel['date'] == pd.Timestamp(date)].dropna(subset=['forward_return'] + ratios)

    if len(df) < 10:
        return pd.DataFrame()

    from sklearn.linear_model import LinearRegression
    from sklearn.preprocessing import StandardScaler

    X = df[ratios].values
    y = df['forward_return'].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    reg = LinearRegression().fit(X_scaled, y)

    results = []
    for i, ratio in enumerate(ratios):
        results.append({
            'ratio': ratio,
            'coefficient': reg.coef_[i],
            'standardized_coef': reg.coef_[i]  # Since X is standardized
        })

    results.append({
        'ratio': 'INTERCEPT',
        'coefficient': reg.intercept_,
        'standardized_coef': reg.intercept_
    })

    result_df = pd.DataFrame(results)
    result_df['date'] = date
    result_df['n_obs'] = len(df)
    result_df['r_squared'] = reg.score(X_scaled, y)

    return result_df