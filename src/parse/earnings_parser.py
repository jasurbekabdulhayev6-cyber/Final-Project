"""
Earnings Table Parser — Extract and track earnings announcements from daily snapshots.

The earnings table on each company page (revenue, operating profit, operating margin, ROE,
debt ratio, EPS, BPS, dividends, including estimates marked E) does not change every day.
The archive saved it every day — so the day the table changes is the earnings announcement date.

This module:
1. Parses the earnings table from daily snapshots
2. Detects when the table changes (announcement dates)
3. Compares estimates vs actuals
4. Computes estimate errors by sector
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import Optional, List, Dict, Tuple
from pathlib import Path
import hashlib
import json


@dataclass
class EarningsRecord:
    """Single earnings table record for a company on a date."""
    date: str
    stock_code: str
    company_name: str
    sector: str
    # Annual data (most recent fiscal year)
    revenue: Optional[float] = None
    operating_profit: Optional[float] = None
    operating_margin: Optional[float] = None
    roe: Optional[float] = None
    debt_ratio: Optional[float] = None
    eps: Optional[float] = None
    bps: Optional[float] = None
    dividend_per_share: Optional[float] = None
    # Estimate flags
    revenue_is_estimate: bool = False
    op_is_estimate: bool = False
    eps_is_estimate: bool = False
    # Table hash for change detection
    table_hash: str = ""


def compute_table_hash(record: EarningsRecord) -> str:
    """Compute hash of earnings table values (excluding date/code) for change detection."""
    fields = [
        record.revenue, record.operating_profit, record.operating_margin,
        record.roe, record.debt_ratio, record.eps, record.bps,
        record.dividend_per_share,
        record.revenue_is_estimate, record.op_is_estimate, record.eps_is_estimate
    ]
    # Convert to string, handling None
    s = '|'.join(str(f) if f is not None else 'NULL' for f in fields)
    return hashlib.md5(s.encode()).hexdigest()[:16]


def parse_earnings_table(html: str, date: str, stock_code: str) -> EarningsRecord:
    """
    Parse earnings table from company page HTML.
    Reuses logic from html_parser but focused on earnings table.
    """
    from .html_parser import parse_company_page
    snapshot = parse_company_page(html, date, stock_code)

    record = EarningsRecord(
        date=date,
        stock_code=stock_code,
        company_name=snapshot.company_name,
        sector=snapshot.sector,
        revenue=snapshot.revenue,
        operating_profit=snapshot.operating_profit,
        operating_margin=snapshot.operating_margin,
        roe=snapshot.roe,
        debt_ratio=snapshot.debt_ratio,
        eps=snapshot.eps,
        bps=snapshot.bps,
        dividend_per_share=snapshot.dividend_per_share,
        revenue_is_estimate=snapshot.revenue_is_estimate,
        op_is_estimate=snapshot.op_is_estimate,
        eps_is_estimate=snapshot.eps_is_estimate,
    )
    record.table_hash = compute_table_hash(record)
    return record


def find_earnings_announcement_dates(
    earnings_records: pd.DataFrame,
    min_gap_days: int = 30
) -> pd.DataFrame:
    """
    Detect earnings announcement dates by finding when the earnings table changes.

    Args:
        earnings_records: DataFrame with columns [date, stock_code, table_hash, ...]
        min_gap_days: Minimum days between announcements (filter noise)

    Returns:
        DataFrame with announcement dates per company
    """
    # Sort by company and date
    df = earnings_records.sort_values(['stock_code', 'date']).copy()

    # Detect hash changes
    df['prev_hash'] = df.groupby('stock_code')['table_hash'].shift(1)
    df['hash_changed'] = df['table_hash'] != df['prev_hash']

    # First record for each company is also a "change" (initial)
    first_dates = df.groupby('stock_code')['date'].transform('min')
    df.loc[df['date'] == first_dates, 'hash_changed'] = True

    # Filter to changed dates only
    announcements = df[df['hash_changed']].copy()

    # Filter by minimum gap (remove spurious changes)
    announcements = announcements.sort_values(['stock_code', 'date'])
    announcements['days_since_last'] = announcements.groupby('stock_code')['date'].diff().dt.days
    announcements = announcements[
        (announcements['days_since_last'].isna()) |
        (announcements['days_since_last'] >= min_gap_days)
    ]

    return announcements[['date', 'stock_code', 'company_name', 'sector', 'table_hash']].reset_index(drop=True)


def compute_estimate_errors(
    earnings_records: pd.DataFrame,
    announcements: pd.DataFrame,
    lookback_days: int = 90
) -> pd.DataFrame:
    """
    Compute estimate errors by comparing estimates (before announcement) vs actuals (after).

    For each announcement:
    - Find the last estimate record before announcement (within lookback_days)
    - Find the first actual record after announcement
    - Compute error = (actual - estimate) / |estimate|
    """
    errors = []

    for _, ann in announcements.iterrows():
        code = ann['stock_code']
        ann_date = pd.Timestamp(ann['date'])

        # Company records
        company_records = earnings_records[
            (earnings_records['stock_code'] == code)
        ].sort_values('date')

        if len(company_records) < 2:
            continue

        # Find estimate before announcement
        before = company_records[
            (company_records['date'] < ann['date']) &
            (company_records['date'] >= (ann_date - pd.Timedelta(days=lookback_days)).strftime('%Y-%m-%d'))
        ]
        estimate_row = before[before['eps_is_estimate'] | before['revenue_is_estimate'] | before['op_is_estimate']]
        if estimate_row.empty:
            continue
        estimate_row = estimate_row.iloc[-1]  # Last estimate before announcement

        # Find actual after announcement
        after = company_records[company_records['date'] > ann['date']]
        actual_row = after[~(after['eps_is_estimate'] | after['revenue_is_estimate'] | after['op_is_estimate'])]
        if actual_row.empty:
            continue
        actual_row = actual_row.iloc[0]  # First actual after announcement

        # Compute errors for each metric
        for metric in ['revenue', 'operating_profit', 'eps']:
            est_val = estimate_row[metric]
            act_val = actual_row[metric]
            est_flag = estimate_row[f'{metric}_is_estimate'] if metric != 'operating_profit' else estimate_row['op_is_estimate']

            if est_val is not None and act_val is not None and est_val != 0 and est_flag:
                error = (act_val - est_val) / abs(est_val)
                errors.append({
                    'announcement_date': ann['date'],
                    'stock_code': code,
                    'company_name': ann['company_name'],
                    'sector': ann['sector'],
                    'metric': metric,
                    'estimate': est_val,
                    'actual': act_val,
                    'error_pct': error * 100,
                    'direction': 'beat' if error > 0 else 'miss' if error < 0 else 'in_line'
                })

    return pd.DataFrame(errors)


def sector_estimate_error_summary(errors_df: pd.DataFrame) -> pd.DataFrame:
    """Summarize estimate errors by sector."""
    if errors_df.empty:
        return pd.DataFrame()

    summary = errors_df.groupby(['sector', 'metric']).agg(
        n_announcements=('error_pct', 'count'),
        mean_error=('error_pct', 'mean'),
        median_error=('error_pct', 'median'),
        std_error=('error_pct', 'std'),
        beat_rate=('direction', lambda x: (x == 'beat').mean()),
        miss_rate=('direction', lambda x: (x == 'miss').mean()),
        mae=('error_pct', lambda x: x.abs().mean()),
    ).reset_index()

    return summary


def estimate_revision_analysis(
    earnings_records: pd.DataFrame,
    announcements: pd.DataFrame,
    revision_window_days: int = 60
) -> pd.DataFrame:
    """
    Analyze how estimates were revised in the months before announcement.
    Track estimate changes over time for each announcement.
    """
    revisions = []

    for _, ann in announcements.iterrows():
        code = ann['stock_code']
        ann_date = pd.Timestamp(ann['date'])

        company_records = earnings_records[
            (earnings_records['stock_code'] == code) &
            (earnings_records['date'] < ann['date']) &
            (earnings_records['date'] >= (ann_date - pd.Timedelta(days=revision_window_days)).strftime('%Y-%m-%d'))
        ].sort_values('date')

        # Track estimate changes
        estimate_records = company_records[
            company_records['eps_is_estimate'] |
            company_records['revenue_is_estimate'] |
            company_records['op_is_estimate']
        ]

        if len(estimate_records) < 2:
            continue

        for metric in ['revenue', 'operating_profit', 'eps']:
            est_col = f'{metric}_is_estimate' if metric != 'operating_profit' else 'op_is_estimate'
            metric_estimates = estimate_records[estimate_records[est_col]].copy()

            if len(metric_estimates) < 2:
                continue

            # Compute revision from first to last estimate
            first_est = metric_estimates.iloc[0][metric]
            last_est = metric_estimates.iloc[-1][metric]

            if first_est is not None and last_est is not None and first_est != 0:
                revision_pct = (last_est - first_est) / abs(first_est) * 100
                revisions.append({
                    'announcement_date': ann['date'],
                    'stock_code': code,
                    'sector': ann['sector'],
                    'metric': metric,
                    'first_estimate': first_est,
                    'last_estimate': last_est,
                    'revision_pct': revision_pct,
                    'n_revisions': len(metric_estimates),
                })

    return pd.DataFrame(revisions)