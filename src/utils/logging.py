"""
Logging Utilities
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logging(
    log_file: Optional[str] = None,
    level: int = logging.INFO,
    format_string: Optional[str] = None,
) -> logging.Logger:
    """
    Set up application logging.

    Args:
        log_file: Optional path to log file
        level: Logging level
        format_string: Custom format string

    Returns:
        Configured logger
    """
    if format_string is None:
        format_string = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

    # Configure root logger
    logging.basicConfig(
        level=level,
        format=format_string,
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[],
    )

    logger = logging.getLogger()
    logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(logging.Formatter(format_string, datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(console_handler)

    # File handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(format_string, datefmt="%Y-%m-%d %H:%M:%S"))
        logger.addHandler(file_handler)

    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance.

    Args:
        name: Logger name (defaults to calling module)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class ProgressLogger:
    """Logger with progress tracking for long-running operations."""

    def __init__(self, logger: logging.Logger, total: int, description: str = "Progress"):
        self.logger = logger
        self.total = total
        self.current = 0
        self.description = description
        self.last_logged_pct = -1

    def update(self, increment: int = 1, message: str = ""):
        """Update progress."""
        self.current += increment
        pct = int(self.current / self.total * 100) if self.total > 0 else 100

        # Log every 5% or at completion
        if pct >= self.last_logged_pct + 5 or self.current >= self.total:
            self.last_logged_pct = pct
            msg = f"{self.description}: {self.current}/{self.total} ({pct}%)"
            if message:
                msg += f" | {message}"
            self.logger.info(msg)

    def finish(self, message: str = "Completed"):
        """Mark as finished."""
        self.current = self.total
        self.logger.info(f"{self.description}: {message} ({self.total}/{self.total})")


def log_dataframe_info(logger: logging.Logger, df: 'pd.DataFrame', name: str = "DataFrame"):
    """Log DataFrame shape, columns, dtypes, and basic stats."""
    import pandas as pd

    logger.info(f"{name} shape: {df.shape}")
    logger.info(f"{name} columns: {list(df.columns)}")
    logger.info(f"{name} dtypes:\n{df.dtypes}")

    # Memory usage
    mem_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)
    logger.info(f"{name} memory: {mem_mb:.1f} MB")

    # Null counts
    null_counts = df.isnull().sum()
    if null_counts.any():
        logger.info(f"{name} null counts:\n{null_counts[null_counts > 0]}")


def log_step(logger: logging.Logger, step: str, status: str = "START", details: str = ""):
    """Log a pipeline step with consistent formatting."""
    icons = {
        "START": "▶",
        "END": "✓",
        "ERROR": "✗",
        "SKIP": "⊘",
        "WARN": "⚠",
    }
    icon = icons.get(status, "•")
    msg = f"{icon} {step}"
    if details:
        msg += f" | {details}"

    if status == "ERROR":
        logger.error(msg)
    elif status == "WARN":
        logger.warning(msg)
    else:
        logger.info(msg)


if __name__ == "__main__":
    # Test
    logger = setup_logging(level=logging.DEBUG)
    logger.info("Test info message")
    logger.warning("Test warning")
    logger.error("Test error")

    import pandas as pd
    df = pd.DataFrame({'a': [1, 2, None], 'b': [4.0, 5.0, 6.0]})
    log_dataframe_info(logger, df, "TestDF")