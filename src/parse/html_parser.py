from __future__ import annotations
from pathlib import Path

import re
from dataclasses import dataclass
from typing import Optional
from bs4 import BeautifulSoup

from src.utils.en_translator import to_english_name, to_english_sector


@dataclass
class CompanySnapshot:
    date: str
    stock_code: str
    company_name: str = ""
    sector: str = ""
    close_price: Optional[float] = None
    market_cap_100mn: Optional[float] = None
    volume: Optional[int] = None
    revenue: Optional[float] = None
    operating_profit: Optional[float] = None
    operating_margin: Optional[float] = None
    roe: Optional[float] = None
    debt_ratio: Optional[float] = None
    eps: Optional[float] = None
    bps: Optional[float] = None
    dividend_per_share: Optional[float] = None
    revenue_is_estimate: bool = False
    op_is_estimate: bool = False
    eps_is_estimate: bool = False
    earnings_table_hash: str = ""


def parse_krw_value(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    s = re.sub(r"[^\d.\-조억만]", "", str(text).strip())
    if not s or s in {"-", "N/A", "."}:
        return None
    try:
        # Handle Korean units if present: 조 = 10,000 (100mn KRW), 억 = 1 (100mn KRW)
        if "\uC870" in s:
            parts = s.split("\uC870")
            jo = float(parts[0]) if parts[0] not in {"", "."} else 0.0
            eok_str = re.sub(r"[^\d.]", "", parts[1]) if len(parts) > 1 else ""
            eok = float(eok_str) if eok_str not in {"", "."} else 0.0
            return jo * 10000.0 + eok
        if "\uC5B5" in s:
            num_str = re.sub(r"[^\d.]", "", s.split("\uC5B5")[0])
            return float(num_str) if num_str not in {"", "."} else None
        return float(s)
    except ValueError:
        return None


def parse_int_val(text: Optional[str]) -> Optional[int]:
    if not text:
        return None
    m = re.search(r"-?\d[\d,]*", str(text).strip())
    if not m:
        return None
    try:
        return int(float(m.group(0).replace(",", "")))
    except ValueError:
        return None


def parse_float_val(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    m = re.search(r"-?\d[\d,]*\.?\d*", str(text).strip())
    if not m:
        return None
    try:
        return float(m.group(0).replace(",", ""))
    except ValueError:
        return None


def _extract_from_blind_dl(soup: BeautifulSoup) -> tuple[Optional[float], Optional[int]]:
    price: Optional[float] = None
    vol: Optional[int] = None
    for dl in soup.select("dl.blind"):
        dds = [dd.get_text(" ", strip=True) for dd in dl.find_all("dd")]
        for entry in dds:
            # Typical entry: "현재가 5,050 전일대비 상승 170 ... 거래량 327,556"
            if price is None and ("\uD604\uC7AC\uAC00" in entry):
                m_p = re.search(r"\uD604\uC7AC\uAC00\s*([0-9,]+)", entry)
                if m_p:
                    price = parse_float_val(m_p.group(1))
            if vol is None and ("\uAC70\uB798\uB7C9" in entry):
                m_v = re.search(r"\uAC70\uB798\uB7C9\s*([0-9,]+)", entry)
                if m_v:
                    vol = parse_int_val(m_v.group(1))
    return price, vol


def _extract_market_cap_100mn(soup: BeautifulSoup) -> Optional[float]:
    # Look for 시가총액 label in table/th/tr/dt
    for el in soup.find_all(string=lambda s: s and "\uC2DC\uAC00\uCD1D\uC561" in s):
        container = el.find_parent(["tr", "div", "dl", "table"])
        if container:
            txt = " ".join(container.get_text(" ", strip=True).split())
            m = re.search(r"\uC2DC\uAC00\uCD1D\uC561[^\d\-]*([0-9,]+(?:\.[0-9]+)?)", txt)
            if m:
                val = parse_float_val(m.group(1))
                if val is not None:
                    return val
        nxt = el.parent.find_next(["td", "dd", "span", "em"]) if el.parent else None
        if nxt:
            val = parse_krw_value(nxt.get_text(" ", strip=True))
            if val is not None:
                return val
    return None


def _extract_sector(soup: BeautifulSoup) -> str:
    # Check h4.h_sub.sub_tit7 or similar headings containing 업종
    for h in soup.select("h4.h_sub, h4, div.sub_tit7, span"):
        txt = " ".join(h.get_text(" ", strip=True).split())
        if "\uC5C5\uC885" in txt:
            # Extract text after 업종 or 업종명 :
            m = re.search(r"\uC5C5\uC885[^\:\uFF1A]*[\:\uFF1A]\s*([^\(\n]+)", txt)
            if m:
                sec_raw = m.group(1).strip()
                if sec_raw:
                    return to_english_sector(sec_raw)
    return ""


def parse_company_page(html: str, date: str, stock_code: str) -> CompanySnapshot:
    soup = BeautifulSoup(html, "lxml")
    snap = CompanySnapshot(date=date, stock_code=str(stock_code).zfill(6))

    name_tag = soup.select_one(".wrap_company h2 a, .company_name, h2 a")
    if name_tag:
        raw_name = name_tag.get_text(" ", strip=True)
        snap.company_name = to_english_name(raw_name, snap.stock_code)

    snap.sector = _extract_sector(soup)
    snap.close_price, snap.volume = _extract_from_blind_dl(soup)
    snap.market_cap_100mn = _extract_market_cap_100mn(soup)

    return snap


def parse_stock_list_page(html: str, market: str = "KOSPI"):
    soup = BeautifulSoup(html, "lxml")
    rows = []
    for a in soup.select("a[href*='/item/main.naver?code=']"):
        code_m = re.search(r"code=(\d{6})", a.get("href", ""))
        if not code_m:
            continue
        code = code_m.group(1)
        name = to_english_name(a.get_text(" ", strip=True), code)
        if name:
            rows.append({"stock_code": code, "company_name": name, "market": market})
    return rows


def parse_date_from_path(path_str: str) -> str:
    m = re.search(r"(\d{4}-\d{2}-\d{2})", str(path_str))
    return m.group(1) if m else ""


def parse_stock_code_from_filename(filename_or_path: str) -> str:
    stem = Path(str(filename_or_path)).stem
    m = re.search(r"(\d{6})$", stem)
    if m:
        return m.group(1)
    m2 = re.search(r"(\d{6})", stem)
    return m2.group(1) if m2 else stem
