"""
Parse Naver Finance company main page HTML.
Extracts: stock_code, company_name, sector, close_price, market_cap, volume,
and the earnings table (revenue, operating_profit, operating_margin, ROE, debt_ratio, EPS, BPS, dividends, estimates).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from bs4 import BeautifulSoup
import pandas as pd


@dataclass
class CompanySnapshot:
    """Single company snapshot for one date."""
    date: str
    stock_code: str
    company_name: str
    sector: str
    close_price: Optional[float] = None
    market_cap_100mn: Optional[float] = None  # 100 million KRW
    volume: Optional[int] = None
    # Earnings table fields (may be None if not earnings day)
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


def parse_krw_value(text: str) -> Optional[float]:
    """Parse Korean number format (e.g., '1,234', '1.2조', '1,234억') to float."""
    if not text or text.strip() in ('-', 'N/A', ''):
        return None
    text = text.strip().replace(',', '')
    # Handle Korean units
    if '조' in text:
        return float(text.replace('조', '')) * 10000  # 1조 = 10,000억
    if '억' in text:
        return float(text.replace('억', ''))
    if '만' in text:
        return float(text.replace('만', '')) / 10000
    try:
        return float(text)
    except ValueError:
        return None


def parse_ratio(text: str) -> Optional[float]:
    """Parse percentage/ratio text to float (e.g., '12.3%' -> 0.123)."""
    if not text or text.strip() in ('-', 'N/A', ''):
        return None
    text = text.strip().replace('%', '').replace(',', '')
    try:
        return float(text) / 100.0
    except ValueError:
        return None


def parse_int(text: str) -> Optional[int]:
    """Parse integer with commas."""
    if not text or text.strip() in ('-', 'N/A', ''):
        return None
    text = text.strip().replace(',', '')
    try:
        return int(float(text))  # Handle '1,234.00'
    except ValueError:
        return None


def detect_estimate(text: str) -> tuple[Optional[float], bool]:
    """Detect if value is an estimate (marked with E) and parse numeric value."""
    if not text:
        return None, False
    text = text.strip()
    is_estimate = 'E' in text.upper() or '예상' in text or '(E)' in text
    # Remove estimate markers
    clean = text.upper().replace('E', '').replace('(E)', '').replace('예상', '').strip()
    val = parse_krw_value(clean) or parse_ratio(clean) or parse_int(clean)
    return val, is_estimate


def parse_company_page(html: str, date: str, stock_code: str) -> CompanySnapshot:
    """
    Parse a single company's Naver Finance main page HTML.
    Returns CompanySnapshot with all extracted fields.
    """
    soup = BeautifulSoup(html, 'lxml')

    # Initialize snapshot
    snapshot = CompanySnapshot(date=date, stock_code=stock_code)

    # --- 1. Company name & sector ---
    # Naver Finance typically has company name in .wrap_company > h2 > a
    # Sector in .wrap_company > .stxt or similar
    name_tag = soup.select_one('.wrap_company h2 a, .company_name, h2 a')
    if name_tag:
        snapshot.company_name = name_tag.get_text(strip=True)

    # Sector - try multiple selectors
    sector_selectors = [
        '.wrap_company .stxt',  # typical sector text
        '.company_info .sector',
        'span.sector',
        '.item_sector',
    ]
    for sel in sector_selectors:
        tag = soup.select_one(sel)
        if tag:
            sector_text = tag.get_text(strip=True)
            # Clean up: "업종: 반도체" -> "반도체"
            if ':' in sector_text:
                sector_text = sector_text.split(':', 1)[1].strip()
            snapshot.sector = sector_text
            break

    # --- 2. Price & Market Cap & Volume ---
    # Main price area: .today .no_today .blind or .rate_info
    price_tag = soup.select_one('.today .no_today .blind, .rate_info .blind, .no_today .blind')
    if price_tag:
        snapshot.close_price = parse_int(price_tag.get_text(strip=True))

    # Market cap: usually in .market_cap or similar
    mktcap_selectors = [
        '.market_sum .blind',
        '.market_cap .blind',
        '.info_marketcap .blind',
        'em[id*="market"] .blind',
    ]
    for sel in mktcap_selectors:
        tag = soup.select_one(sel)
        if tag:
            snapshot.market_cap_100mn = parse_krw_value(tag.get_text(strip=True))
            break

    # Volume: .volume .blind or similar
    vol_tag = soup.select_one('.volume .blind, .trading_volume .blind, .info_volume .blind')
    if vol_tag:
        snapshot.volume = parse_int(vol_tag.get_text(strip=True))

    # --- 3. Earnings Table ---
    # Naver Finance earnings table is usually in a table with class .tb_type1 or similar
    # Headers: 구분, 매출액, 영업이익, 영업이익률, ROE, 부채비율, EPS, BPS, 주당배당금
    # Rows: 연간, 분기, 추정(E)

    earnings_table = soup.select_one('table.tb_type1, table.tb_type2, .table_earnings, table[summary*="실적"]')

    if earnings_table:
        rows = earnings_table.select('tbody tr, tr')
        for row in rows:
            cells = row.select('th, td')
            if len(cells) < 2:
                continue

            # First cell is metric name
            metric = cells[0].get_text(strip=True)

            # Find the most recent value (usually first data column after header)
            # Annual data is typically in the first data column
            for cell in cells[1:]:
                text = cell.get_text(strip=True)
                if text and text not in ('-', 'N/A', ''):
                    val, is_est = detect_estimate(text)
                    if val is not None:
                        # Map metric to field
                        metric_lower = metric.lower()
                        if '매출' in metric or 'revenue' in metric_lower:
                            snapshot.revenue = val
                            snapshot.revenue_is_estimate = is_est
                        elif '영업이익' in metric and '률' not in metric:
                            snapshot.operating_profit = val
                            snapshot.op_is_estimate = is_est
                        elif '영업이익률' in metric or 'operating margin' in metric_lower:
                            snapshot.operating_margin = val
                        elif 'roe' in metric_lower:
                            snapshot.roe = val
                        elif '부채' in metric or 'debt' in metric_lower:
                            snapshot.debt_ratio = val
                        elif 'eps' in metric_lower or '주당순이익' in metric:
                            snapshot.eps = val
                            snapshot.eps_is_estimate = is_est
                        elif 'bps' in metric_lower or '주당자산' in metric:
                            snapshot.bps = val
                        elif '배당' in metric or 'dividend' in metric_lower:
                            snapshot.dividend_per_share = val
                    break  # Take first non-empty value

    return snapshot


def parse_stock_list_page(html: str) -> List[Dict[str, str]]:
    """
    Parse the stock list page (if available) to get all stock codes, names, sectors.
    Returns list of dicts: {stock_code, company_name, sector}
    """
    soup = BeautifulSoup(html, 'lxml')
    stocks = []

    # Typical stock list table
    table = soup.select_one('table.type_1, table.type_2, .stock_list_table')
    if table:
        for row in table.select('tbody tr'):
            cols = row.select('td')
            if len(cols) >= 3:
                # Usually: code, name, sector
                code_link = cols[0].select_one('a')
                if code_link:
                    href = code_link.get('href', '')
                    code_match = re.search(r'code=(\d+)', href)
                    if code_match:
                        stock_code = code_match.group(1)
                        name = code_link.get_text(strip=True)
                        sector = cols[2].get_text(strip=True) if len(cols) > 2 else ''
                        stocks.append({
                            'stock_code': stock_code,
                            'company_name': name,
                            'sector': sector
                        })
    return stocks


def parse_date_from_path(filepath: str) -> Optional[str]:
    """Extract date from file path like /mnt/data/stock/2024-01-15/005930.html"""
    import os
    # Get parent directory name
    parent = os.path.basename(os.path.dirname(filepath))
    # Validate YYYY-MM-DD format
    if re.match(r'^\d{4}-\d{2}-\d{2}$', parent):
        return parent
    return None


def parse_stock_code_from_filename(filename: str) -> Optional[str]:
    """Extract 6-digit stock code from filename like 005930.html"""
    match = re.match(r'^(\d{6})\.html$', filename)
    return match.group(1) if match else None