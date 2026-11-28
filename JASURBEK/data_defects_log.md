# Data Defects & Handling Record — Korean Stock Archive (~2.5 Years)

## 1. Archive Coverage & Parsing Audit
| Audit Dimension | Count / Range | Notes & Verification |
| :--- | :--- | :--- |
| **Raw HTML Archive Files Scanned** | `2,403,074` files | Located on server at `/mnt/data/stock/YYYY-MM-DD/<stock_code>.html` |
| **Valid Market Snapshot Rows** | `2,402,780` rows | Trading dates `2024-03-27` through `2026-09-02` (`591` trading days) |
| **Unique Listed Companies** | `4,836` tickers | Includes full-period firms (`3,518`) and partial-period listings/delistings (`1,318`) |
| **Cleaned English Sectors** | `90` sectors | Standardized from raw Naver sector labels |
| **Valid Earnings Table (`Table 3`) Rows** | `1,553,195` rows | Parsed via parallel `lxml` extractor (`JASURBEK/earnings_parsed.parquet`) |
| **HTML Pages Without Valid Earnings Table** | `849,879` files | ETFs, ETNs, SPACs, newly listed shells, or malformed/incomplete HTML snapshots |

---

## 2. Specific Defects Identified & Exact Remediation Rules

### Defect 1: Delisted Companies & Mid-Period New Listings (Survivorship Bias)
- **Observation:** Out of `4,836` unique stock codes, `1,318` companies appear in fewer than 90% of trading days because they were newly listed (IPOs), suspended, or delisted during the 2.5-year window.
- **How Handled:** All valid company-days are retained in daily return panels up to each company's final trading date. For sector index construction (Q2, Q3), daily returns use only companies present on consecutive trading days weighted by prior-day market capitalization rather than endpoint-only averages.
- **Impact on Trust:** Eliminates survivorship bias in daily sector indices; cumulative company-level comparisons (Q5, Q9) explicitly note partial-history firms.

### Defect 2: Stock Splits, Reverse Splits, and Extreme Single-Day Price Jumps
- **Observation:** `653` company-day observations exhibited raw single-day price changes outside `[-50%, +50%]`, driven primarily by stock splits, reverse splits, capital reductions, or trading halts/resumptions rather than organic market returns.
- **How Handled:** Single-day returns outside `[-50%, +50%]` are set to `NaN` (winsorized/excluded from return compounding) and logged here rather than distorting sector returns or volatility estimates.
- **Impact on Trust:** Prevents artificial 10x or -90% split artifacts from dominating sector cumulative returns (Q2, Q5) and daily volatility (Q8).

### Defect 3: Corrupted, Suffixed, or Romanized Korean Sector Labels
- **Observation:** `1,579,130` raw snapshot rows contained missing sector tags, non-sector scraping artifacts (e.g., `"Jaemujeongbo"`, `"Bungi Gijun"`, `"Invalid_Sector"`, percentage strings), or unstandardized Korean romanizations.
- **How Handled:** Suffixes were stripped via regex, corrupted strings were routed to `"Other"`, and all sector identifiers were mapped to standardized English industry names. Sectors with fewer than 3 companies were excluded from cross-sector dispersion calculations (Q2).
- **Impact on Trust:** Ensures clean, unambiguous English sector aggregation without duplicate split categories.

### Defect 4: Missing & Unreadable Financial Table Cells (`Table 3`)
- **Observation:** Within `JASURBEK/earnings_parsed.parquet` (`1,553,195` rows), analyst estimate columns marked `(E)` are populated primarily for covered mid/large-cap companies (`332,574` operating profit estimates vs. `1,551,742` actual operating profit rows), and certain cells contain `"-"` or `"N/A"`.
- **How Handled:** Placeholder strings (`"-"`, `"N/A"`) are converted to `NaN` rather than zero. Ratio denominators near zero (such as operating profit estimates close to `0` in Q7 or `BPS <= 0` in Q9) are filtered out and extreme ratios are clipped.
- **Impact on Trust:** Prevents zero-imputation bias in operating margin (Q5), debt ratio (Q8), and valuation multiples (Q9).

### Defect 5: Missing Market-Cap, Volume, and Dividend Fields
- **Observation:** `294` raw rows lacked valid positive close prices, `35` lacked positive market cap, and `1` lacked volume. Additionally, Naver Finance daily closing prices are unadjusted for cash dividends.
- **How Handled:** Rows without positive close prices are dropped; zero-volume suspension days are excluded from volume-spike baselines (Q4); high-dividend sectors (Banks, Insurance, Telecommunications, Utilities) are explicitly noted as having price-only returns that understate total shareholder return.
- **Impact on Trust:** Transparently bounds precision for dividend-heavy sectors while keeping price-return comparisons consistent across all 2,600+ companies.
