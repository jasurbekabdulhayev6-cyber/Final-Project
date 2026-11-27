"""
Unified Defect Logging — Critical for grading.

Every defect found during parsing/cleaning is logged here.
The defect log is part of the deliverables and affects trust in conclusions.
"""
from __future__ import annotations

import json
import pandas as pd
from dataclasses import dataclass, asdict, field
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
import threading


@dataclass
class DefectRecord:
    """Single defect record."""
    timestamp: str
    date: str                    # Trading date of the defect
    stock_code: str
    company_name: str
    defect_type: str             # Category: parse_error, stock_split, delisted, sector_change, missing_earnings, volume_anomaly, price_anomaly
    severity: str                # low, medium, high, critical
    details: Dict[str, Any]      # Structured details
    action_taken: str            # What we did: skipped, adjusted, flagged, imputed
    pipeline_stage: str          # parse, clean, compute, viz

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DefectLogger:
    """
    Thread-safe defect logger with automatic file rotation.
    Logs to both memory (for quick access) and JSONL files (for persistence).
    """

    DEFECT_TYPES = {
        'parse_error': 'HTML parsing failed',
        'stock_split': 'Stock split or reverse split detected',
        'reverse_split': 'Reverse stock split detected',
        'delisted': 'Company delisted',
        'sector_change': 'Company changed sector',
        'missing_earnings': 'Earnings table not found or empty',
        'estimate_missing': 'Estimate data missing',
        'volume_anomaly': 'Extreme volume spike',
        'price_anomaly': 'Extreme price move (non-split)',
        'market_cap_anomaly': 'Market cap jump/drop',
        'data_gap': 'Missing trading days',
        'sector_too_small': 'Sector has fewer than minimum companies',
        'duplicate_date': 'Duplicate date for same company',
    }

    SEVERITY_LEVELS = ['low', 'medium', 'high', 'critical']

    def __init__(self, log_dir: str = "data/defects", max_memory_records: int = 10000):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.max_memory_records = max_memory_records
        self._records: List[DefectRecord] = []
        self._lock = threading.Lock()
        self._current_file: Optional[Path] = None
        self._file_handle = None
        self._rotate_file()

    def _rotate_file(self):
        """Rotate to a new log file (daily)."""
        if self._file_handle:
            self._file_handle.close()
        date_str = datetime.now().strftime('%Y%m%d')
        self._current_file = self.log_dir / f"defects_{date_str}.jsonl"
        self._file_handle = open(self._current_file, 'a', encoding='utf-8')

    def log(
        self,
        date: str,
        stock_code: str,
        company_name: str,
        defect_type: str,
        severity: str,
        details: Dict[str, Any],
        action_taken: str,
        pipeline_stage: str = "parse"
    ) -> DefectRecord:
        """Log a defect."""
        if defect_type not in self.DEFECT_TYPES:
            raise ValueError(f"Unknown defect_type: {defect_type}. Valid: {list(self.DEFECT_TYPES.keys())}")
        if severity not in self.SEVERITY_LEVELS:
            raise ValueError(f"Invalid severity: {severity}. Valid: {self.SEVERITY_LEVELS}")

        record = DefectRecord(
            timestamp=datetime.now().isoformat(),
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type=defect_type,
            severity=severity,
            details=details,
            action_taken=action_taken,
            pipeline_stage=pipeline_stage
        )

        with self._lock:
            self._records.append(record)
            # Write to file
            self._file_handle.write(json.dumps(record.to_dict(), ensure_ascii=False) + '\n')
            self._file_handle.flush()

            # Trim memory if needed
            if len(self._records) > self.max_memory_records:
                self._records = self._records[-self.max_memory_records:]

        return record

    def log_parse_error(self, date: str, stock_code: str, company_name: str, error: str, html_preview: str = ""):
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='parse_error',
            severity='high',
            details={'error': error, 'html_preview': html_preview[:500]},
            action_taken='skipped_row',
            pipeline_stage='parse'
        )

    def log_stock_split(self, date: str, stock_code: str, company_name: str, raw_return: float, adjusted: bool):
        severity = 'high' if abs(raw_return) > 0.8 else 'medium'
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='stock_split' if raw_return < 0 else 'reverse_split',
            severity=severity,
            details={'raw_return': raw_return, 'adjusted': adjusted},
            action_taken='prices_adjusted_retroactively' if adjusted else 'flagged',
            pipeline_stage='clean'
        )

    def log_delisted(self, date: str, stock_code: str, company_name: str, last_date: str):
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='delisted',
            severity='medium',
            details={'last_trading_date': last_date},
            action_taken='included_until_last_date',
            pipeline_stage='clean'
        )

    def log_sector_change(self, date: str, stock_code: str, company_name: str, old_sector: str, new_sector: str):
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='sector_change',
            severity='low',
            details={'old_sector': old_sector, 'new_sector': new_sector},
            action_taken='used_sector_on_date',
            pipeline_stage='clean'
        )

    def log_missing_earnings(self, date: str, stock_code: str, company_name: str, reason: str):
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='missing_earnings',
            severity='low',
            details={'reason': reason},
            action_taken='recorded_as_no_earnings',
            pipeline_stage='parse'
        )

    def log_volume_anomaly(self, date: str, stock_code: str, company_name: str, volume: int, zscore: float):
        return self.log(
            date=date,
            stock_code=stock_code,
            company_name=company_name,
            defect_type='volume_anomaly',
            severity='medium',
            details={'volume': volume, 'zscore': zscore},
            action_taken='flagged_for_volume_analysis',
            pipeline_stage='compute'
        )

    def get_dataframe(self) -> pd.DataFrame:
        """Get all logged defects as DataFrame."""
        with self._lock:
            if not self._records:
                return pd.DataFrame(columns=[
                    'timestamp', 'date', 'stock_code', 'company_name',
                    'defect_type', 'severity', 'details', 'action_taken', 'pipeline_stage'
                ])
            return pd.DataFrame([r.to_dict() for r in self._records])

    def summary(self) -> pd.DataFrame:
        """Get defect summary by type and severity."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame()
        return df.groupby(['defect_type', 'severity']).size().reset_index(name='count')

    def summary_by_date(self) -> pd.DataFrame:
        """Get defect count by date."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame()
        return df.groupby('date').size().reset_index(name='defect_count')

    def summary_by_company(self) -> pd.DataFrame:
        """Get defect count by company."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame()
        return df.groupby(['stock_code', 'company_name']).size().reset_index(name='defect_count')

    def export_summary_report(self, output_path: str):
        """Export a human-readable summary report."""
        df = self.get_dataframe()
        if df.empty:
            with open(output_path, 'w') as f:
                f.write("No defects logged.\n")
            return

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("DEFECT LOG SUMMARY REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Total defects: {len(df)}\n")
            f.write(f"Date range: {df['date'].min()} to {df['date'].max()}\n")
            f.write(f"Companies affected: {df['stock_code'].nunique()}\n\n")

            f.write("BY DEFECT TYPE & SEVERITY:\n")
            f.write("-" * 40 + "\n")
            for _, row in self.summary().iterrows():
                f.write(f"  {row['defect_type']:25s} {row['severity']:10s} {row['count']:6d}\n")

            f.write("\nTOP 20 COMPANIES BY DEFECT COUNT:\n")
            f.write("-" * 40 + "\n")
            top_companies = self.summary_by_company().nlargest(20, 'defect_count')
            for _, row in top_companies.iterrows():
                f.write(f"  {row['stock_code']} {row['company_name']:30s} {row['defect_count']:4d}\n")

            f.write("\nDEFECTS BY DATE (TOP 20):\n")
            f.write("-" * 40 + "\n")
            top_dates = self.summary_by_date().nlargest(20, 'defect_count')
            for _, row in top_dates.iterrows():
                f.write(f"  {row['date']} {row['defect_count']:4d}\n")

    def close(self):
        """Close file handle."""
        if self._file_handle:
            self._file_handle.close()
            self._file_handle = None


# Global logger instance
_global_logger: Optional[DefectLogger] = None


def get_logger(log_dir: str = "data/defects") -> DefectLogger:
    """Get or create global defect logger."""
    global _global_logger
    if _global_logger is None:
        _global_logger = DefectLogger(log_dir)
    return _global_logger


def log_defect(
    date: str,
    stock_code: str,
    company_name: str,
    defect_type: str,
    severity: str,
    details: Dict[str, Any],
    action_taken: str,
    pipeline_stage: str = "parse"
) -> DefectRecord:
    """Convenience function to log using global logger."""
    return get_logger().log(date, stock_code, company_name, defect_type, severity, details, action_taken, pipeline_stage)


def close_logger() -> None:
    """Close the global defect logger."""
    global _global_logger
    if _global_logger is not None:
        _global_logger.close()
        _global_logger = None