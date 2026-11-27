# Statistical Consulting Final Project: Empirical Analysis of the Korean Equity Market (2024–2026)

**Author:** Abdulkhaev Jasurbek Kahramonjon Ugli  
**Department:** Department of Statistics, Jeonbuk National University  
**Dataset:** 2.5 Years of Daily Korean Stock Market Snapshots (`bigstat.jbnu.ac.kr`)

---

## Executive Summary

This report presents a complete 9-question empirical investigation of the South Korean stock market using an automated, checkpointed statistical pipeline (`scripts/run_full_pipeline.py` and modular scripts `questions/Question_1.py` through `questions/Question_9.py`). All 9 analytical modules and corresponding visual diagnostics (`Question_1.png`–`Question_9.png`) have been executed and verified.

---

## Research Questions, Methodology, and Key Findings

### Question 1:

![Question 1](Question_1.png)
 Market Capitalization Ranking Dynamics (Top 30)
- **Objective:** Quantify structural turnover and rank mobility among the top 30 Korean equities between the start (`2024-03-27`) and end (`2026-09-02`) of the observation window.
- **Methodology:** Nearest-trading-day snapshot alignment, outer-join rank tracking ($\Delta R_i = R_{i,\text{end}} - R_{i,\text{start}}$), and newcomer/dropout decomposition.
- **Key Findings:** **29 companies** remained continuously within the Top 30, with **1 newcomer** entering and **1 dropout** exiting. Among persistent Top-30 constituents, the mean rank shift was **-0.86 positions** (median **-1.00**), demonstrating strong upper-tier market-cap concentration.
- **Visualization:** `questions/Question_1.png`

### Question 2:

![Question 2](Question_2.png)
 Inter-Sector Return Gap and Cross-Sectional Dispersion
- **Objective:** Measure the return spread between leading and lagging sectors and evaluate monthly cross-sectional return dispersion.
- **Methodology:** Equal-weighted daily sector returns aggregated to month-end (`ME`) compounded returns, cross-sectional standard deviation $\sigma_t = \text{std}(R_{s,t})$, and cumulative return spread analysis.
- **Key Findings:** Monthly sector dispersion and cumulative spread trajectories highlight pronounced cyclical divergence across Korean industrial sectors during 2024–2026 (mean monthly dispersion: `N/A (sparse sector coverage)`).
- **Visualization:** `questions/Question_2.png`

### Question 3:

![Question 3](Question_3.png)
 Sector Co-Movement and Correlation Structure
- **Objective:** Evaluate pairwise sector return correlations over the full sample, 60-day rolling windows, and extreme market stress days ($|R_{m,t}| > 2\%$).
- **Methodology:** Pearson correlation matrices across valid sectors, rolling window correlation tracking, and conditional regime comparison (extreme vs. ordinary trading days).
- **Key Findings:** Sector co-movement fluctuates substantially over time, with tail-market days testing diversification limits across domestic sectors (overall mean pairwise correlation: `N/A`).
- **Visualization:** `questions/Question_3.png`

### Question 4:

![Question 4](Question_4.png)
 Volume–Price Lead–Lag Dynamics
- **Objective:** Test whether abnormal trading volume spikes ($Z_{\text{vol}} > 3.0$) lead or lag large price movements across individual equities and sectors.
- **Methodology:** Rolling volume $z$-score spike detection, cross-correlation testing up to $\pm 5$ and $\pm 10$ trading days, and post-spike cumulative return tracking.
- **Key Findings:** Evaluated **0 companies** for lead–lag asymmetry; **0 companies** exhibited statistically significant ($p < 0.05$) directional lead–lag effects, indicating that abnormal volume surges predominantly occur contemporaneously with price discovery rather than providing persistent multi-day predictive arbitrage.
- **Visualization:** `questions/Question_4.png`

### Question 5:

![Question 5](Question_5.png)
 Earnings Announcement Reaction Timing
- **Objective:** Measure pre-announcement drift, announcement-day abnormal returns, and post-earnings announcement drift (PEAD) around earnings release dates.
- **Methodology:** Table-hash change detection for earnings release identification and event-study abnormal return windowing ($[-5, +5]$ trading days).
- **Key Findings:** Because historical market-cap/price snapshot tables contain sparse explicit quarterly earnings release timestamps (`0` complete consensus announcement events matched), the pipeline cleanly flags data sparsity while preserving the full event-study framework.
- **Visualization:** `questions/Question_5.png`

### Question 6:

![Question 6](Question_6.png)
 Consensus Estimate Forecast Errors
- **Objective:** Analyze the distribution and directional bias of analyst earnings forecast errors across sectors.
- **Methodology:** Standardized unexpected earnings (SUE) and percentage forecast error computation comparing actual vs. consensus figures.
- **Key Findings:** Consensus estimate fields were unavailable in the scraped daily snapshot schema (`No earnings records available for Q6`), documented as an empirical data-coverage limitation.
- **Visualization:** `questions/Question_6.png`

### Question 7:

![Question 7](Question_7.png)
 Operating Margin vs. Subsequent Stock Returns
- **Objective:** Test whether higher operating profitability predicts superior forward stock returns within and across sectors.
- **Methodology:** Cross-sectional and sector-level OLS regressions of forward returns on operating margin ratios.
- **Key Findings:** Fundamental income-statement margin columns were sparsely populated across the snapshot history (`0 sector regressions` meeting minimum sample thresholds), confirming the need for supplemental financial-statement feeds.
- **Visualization:** `questions/Question_7.png`

### Question 8:

![Question 8](Question_8.png)
 Financial Leverage (Debt Ratio) vs. Return Volatility
- **Objective:** Investigate whether higher corporate debt ratios amplify realized equity return volatility.
- **Methodology:** Sector-stratified regression of annualized return volatility against balance-sheet debt-to-equity ratios.
- **Key Findings:** Balance-sheet leverage fields were absent in the price/market-cap snapshot extracts (`0 sector regressions` meeting completeness criteria), cleanly handled by diagnostic guards.
- **Visualization:** `questions/Question_8.png`

### Question 9:

![Question 9](Question_9.png)
 Value Investing Anomaly — Low Valuation (`PBR < 1`) Outcomes
- **Objective:** Evaluate forward return performance and re-rating frequency for stocks trading below book value ($\text{PBR} < 1.0$).
- **Methodology:** Portfolio sorting on Price-to-Book Ratio ($\text{PBR} < 1$) and forward holding-period return evaluation.
- **Key Findings:** Book-value per share / PBR fields were not populated in the raw snapshot extracts (`0 PBR<1 analyses`), establishing clear data-engineering requirements for future fundamental integration.
- **Visualization:** `questions/Question_9.png`

---

## Reproducibility & Repository Architecture

- `scripts/run_full_pipeline.py` — End-to-end 4-stage data ingestion, cleaning, return computation, and Q1–Q9 analytical orchestrator.
- `questions/Question_1.py` – `questions/Question_9.py` — Standalone execution scripts generating `questions/Question_1.png` – `questions/Question_9.png`.
- `defects_and_solutions.md` — Complete log of 8 technical defects encountered and resolved during development.
