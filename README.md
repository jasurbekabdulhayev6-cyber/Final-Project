# Statistical Consulting Final Project — South Korea Stock Market Analysis

**Course:** Statistical Consulting in the Age of AI  
**Project:** Final Project — Presentation 1 (All Sectors) + Presentation 2 (Single Sector Deep Dive)  
**Data:** Naver Finance stock archive — ~1.5M HTML files, 600 trading days × ~2,600 companies, ~200 GB  
**Server path:** `/mnt/data/stock/YYYY-MM-DD/<stock_code>.html`

---

## 📋 Project Overview

### Presentation 1: All Sectors (9 Questions)
| # | Category | Question |
|---|----------|----------|
| 1 | Common | How much did the market-cap ranking change over 2.5 years? |
| 2 | Common | Did the gap in returns between sectors widen or narrow? |
| 3 | Common | Do sectors move together or separately? |
| 4 | Common | Does trading volume lead price or follow it? |
| 5 | Financial | Did sectors with higher operating margins also have higher stock returns? |
| 6 | Financial | After an earnings announcement, how many days does it take for the price to finish reacting? |
| 7 | Financial | In which sector were the estimates most wrong? |
| 8 | Financial | Were sectors with higher debt ratios more volatile? |
| 9 | Financial | What happened to companies with PBR below 1 over the 2.5 years? |

### Presentation 2: Single Sector Deep Dive
- Re-ask all 9 questions **within one chosen sector**
- Company-level analysis
- Industry reports vs. data comparison
- One-page client summary (no statistical jargon)

---

## 🗂️ Repository Structure

```
Final-Project/
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── config.yaml                    # All parameters (period, thresholds, exclusions)
├── .gitignore
├── CLAUDE.md                      # Project instructions for Claude Code
├── data/
│   ├── processed/                 # Parsed parquet files (not tracked)
│   └── defects/                   # Defect logs (tracked)
├── src/
│   ├── __init__.py
│   ├── parse/
│   │   ├── __init__.py
│   │   ├── html_parser.py         # Parse company main page HTML
│   │   ├── earnings_parser.py     # Parse earnings table (revenue, OP, margin, ROE, debt, EPS, BPS, dividends, estimates)
│   │   └── validate_parser.py     # Validate parser against stock_archive_example.py
│   ├── clean/
│   │   ├── __init__.py
│   │   ├── handle_splits.py       # Detect & adjust stock splits / reverse splits
│   │   ├── handle_delisted.py     # Track delisted companies
│   │   ├── handle_sector_change.py # Track sector reclassifications
│   │   └── defect_logger.py       # Unified defect logging
│   ├── compute/
│   │   ├── __init__.py
│   │   ├── returns.py             # Cap-weighted & equal-weighted returns
│   │   ├── sector_stats.py        # Sector-level aggregates
│   │   ├── correlation.py         # Sector correlation matrices
│   │   ├── volume_price.py        # Volume spike → future returns
│   │   ├── earnings_analysis.py   # Earnings reaction, estimate errors
│   │   ├── financial_ratios.py    # Margin, debt ratio, PBR, ROE analysis
│   │   └── uncertainty.py         # Definition sensitivity analysis
│   ├── viz/
│   │   ├── __init__.py
│   │   ├── charts_p1.py           # Presentation 1 charts
│   │   ├── charts_p2.py           # Presentation 2 charts
│   │   └── interactive.py         # Bonus: GitHub Pages interactive viz
│   └── utils/
│       ├── __init__.py
│       ├── io.py                  # Server reading, parquet I/O, checkpoints
│       └── logging.py
├── notebooks/
│   ├── 01_explore_archive.ipynb   # Archive coverage, defect summary
│   ├── 02_common_questions.ipynb  # Questions 1–4
│   ├── 03_financial_questions.ipynb # Questions 5–9
│   ├── 04_presentation1.ipynb     # P1 slides assembly
│   ├── 05_sector_deep_dive.ipynb  # Chosen sector analysis
│   └── 06_presentation2.ipynb     # P2 slides + client summary
├── slides/
│   ├── presentation1/             # P1 slides (PDF/Markdown)
│   ├── presentation2/             # P2 slides
│   └── client_summary.md          # One-page client summary
├── definition_notes/
│   ├── q1_ranking_change.md
│   ├── q2_sector_gap.md
│   ├── q3_sector_correlation.md
│   ├── q4_volume_price.md
│   ├── q5_margin_return.md
│   ├── q6_earnings_reaction.md
│   ├── q7_estimate_error.md
│   ├── q8_debt_volatility.md
│   └── q9_pbr_under1.md
├── weekly_uploads/
│   ├── week1/
│   │   ├── chart.png
│   │   ├── question.md
│   │   └── code_snapshot/
│   └── week2/
├── scripts/
│   ├── run_full_pipeline.py       # Full end-to-end pipeline (resumable)
│   ├── resume_pipeline.py         # Resume from checkpoint
│   └── deploy_github_pages.py     # Deploy interactive viz
└── tests/
    ├── test_parser.py
    ├── test_returns.py
    └── test_defects.py
```

---

## ⚙️ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Parameters
Edit `config.yaml`:
```yaml
data:
  server_root: "/mnt/data/stock"
  start_date: "2022-07-01"
  end_date: "2024-12-31"
  min_companies_per_sector: 3

processing:
  batch_size: 50
  checkpoint_every: 20
  max_workers: 8

definitions:
  return_type: "arithmetic"      # "arithmetic" or "log"
  weighting: "cap_weighted"      # "cap_weighted" or "equal_weighted"
  split_threshold: 0.50          # ±50% daily return = split
  volume_spike_zscore: 3.0       # Volume spike definition
  min_market_cap_100mn: 10       # Exclude microcaps
```

### 3. Run Parser Validation (First Step!)
```bash
python -m src.parse.validate_parser --test-dates 2024-01-01,2024-01-02 --test-codes 005930,000660,035420
```

### 4. Run Full Pipeline (Resumable)
```bash
python scripts/run_full_pipeline.py --config config.yaml
```

### 5. Generate Charts for Presentation 1
```bash
python -m notebooks.04_presentation1
```

---

## 📊 Key Definitions (Must Be Stated in Presentation)

Each question requires a **Definition Note** (see `definition_notes/`). Template:

```markdown
**Client words:** "..."
**Key quantity:** ...
**Computation options:** (a) ... (b) ... I use (a) because ...
**Excluded:** ... Reason: ...
**Sensitivity:** If I switch to (b), conclusion changes by ...
**One line to client:** "..."
**Trust level:** ...
```

---

## 🐛 Defect Handling (Critical for Grading)

All defects logged to `data/defects/`:
| Defect Type | Detection | Handling |
|-------------|-----------|----------|
| Failed HTML parse | Parser exception | Log file + company + date, skip row |
| Missing earnings table | Table not found | Record as "no earnings that day" |
| Stock split | Daily return > 50% or < -50% | Adjust prices retroactively, log |
| Delisted company | No HTML after date | Track last date, include until then |
| Sector change | Sector field differs | Use sector-on-date, log transition |
| Estimate (E) vs actual | Earnings table has "E" marker | Separate estimate/actual, compute error |

**Defect Log Schema:**
```python
{
    "date": "2024-01-15",
    "stock_code": "005930",
    "company_name": "Samsung Electronics",
    "defect_type": "stock_split",
    "severity": "high",
    "details": {"raw_return": -0.52, "adjusted": True},
    "action_taken": "prices_adjusted_retroactively"
}
```

---

## 📅 Weekly Deliverables

| Week | Upload (Day Before Meeting) | Meeting Checks |
|------|----------------------------|----------------|
| 1 | Archive coverage chart, Q1–Q2 definition notes, sector choice | Read whole archive? Charts for Q1–Q4 started? |
| 2 | Draft charts for all 9 questions (P1) | Q1–Q4 done? Earnings parser works? Financial charts ready? |

---

## 🎯 Grading Weights

| Component | Weight |
|-----------|--------|
| Presentation 1 | 30% |
| Presentation 2 | 35% |
| Client Summary | 10% |
| Weekly Uploads & Meetings | 15% |
| Reproducibility | 10% |
| **Interactive Viz Bonus** | **+5%** |

---

## 🔧 Reproducibility Checklist

- [ ] `requirements.txt` pinned versions
- [ ] `config.yaml` all parameters externalized
- [ ] `scripts/run_full_pipeline.py` runs end-to-end
- [ ] Checkpoint/resume works (`scripts/resume_pipeline.py`)
- [ ] Defect log reproducible
- [ ] Charts regenerate from processed data
- [ ] GitHub Pages interactive viz deploys (`scripts/deploy_github_pages.py`)

---

## 📝 License

Course project — repository stays with student after course ends.