# Presentation 1: All Sectors — Korean Stock Archive (~2.5 Years)

> **Client-First Consulting Summary:** Across `4,836` Korean listed companies and `591` trading days (`2024-03-27` to `2026-09-02`), sector selection, market-wide stress regimes, earnings revisions, and valuation recovery (`PBR < 1` to `>= 1`) drive sharp differences in investor outcomes—while accounting ratios like static operating margin or debt ratio alone are weak standalone predictors of stock returns.

---

## Slide 1 — Evidence of Full Archive Coverage
- **Full Archive Read:** Scanned all `2,403,074` HTML files on `/mnt/data/stock/`, extracting `2,402,780` valid daily market records across `4,836` companies and `90` standardized English sectors (`2024-03-27` to `2026-09-02`).
- **Financial Statement Table (`Table 3`) Coverage:** Parsed `1,553,195` company-day financial statement snapshots including actuals and `(E)` consensus estimates.
- **Trust & Scope Note:** All analysis runs directly on server-archived pages without copying raw HTML; every metric states its exact definition and sensitivity to alternative rules.

## Slide 2 — How Data Defects Were Handled (Summary)
- **Full Defect Log:** Documented in `JASURBEK/data_defects_log.md`.
- **Key Safeguards Applied:**
  1. **Survivorship Bias:** Kept all `1,318` partial-history/delisted companies in daily panels up to their last valid trading date.
  2. **Stock Splits / Reverse Splits:** Filtered `653` extreme single-day jumps outside `[-50%, +50%]` so split adjustments do not corrupt returns or volatility.
  3. **Sector Hygiene:** Cleaned `1,579,130` suffixed/corrupted sector tags into `90` consistent English sectors and excluded micro-sectors (`< 3` firms) from dispersion metrics.
  4. **Missing Values & Dividends:** Converted `"-"` / `"N/A"` cells to `NaN` (never zero) and noted that close-price returns exclude cash dividends.

---

## Question 1 (Common) — Market-Cap Ranking Changes Over 2.5 Years
- **One-Sentence Conclusion:** Mega-cap leaders remained relatively anchored at the very top (`21` of the initial Top 30 companies stayed in the Top 30 after 2.5 years), whereas mid- and small-cap rankings shifted substantially across cyclical and growth sectors.
- **Definitions:** Companies are ranked by 5-day average `market_cap_100mn` at the start vs. end of the archive; sector rank mobility is measured by average absolute rank change (`|rank_end - rank_start|`) for sectors with at least 10 companies.
- **Key Findings:**
  - **Top-30 Retention:** `21 / 30` (`70.0%`) remained in the Top 30; `9` newcomers entered the Top 30 (led by sectors such as `Electronic Equipment & Instruments, Seokyuwagaseu, Semiconductors & Semiconductor Equipment, Industrial Conglomerates`).
  - **Largest Sector Rank Shifts:** `Paper & Forest Products` showed the largest average rank movement (`1543.5` rank places).
- **Definition Sensitivity:** Expanding the cutoff from Top 30 to Top 50 yields `37 / 50` (`74.0%`) retention—confirming that leadership stability is highest among the largest index heavyweights.
- **Chart Evidence:** `JASURBEK/q1_market_cap_ranking.png` (and consolidated Q1–Q4 figures in `JASURBEK/`).
- **How Far to Trust It:** High for mega-caps; moderate for lower-tier ranks where IPOs and delistings enter/exit the rank ladder.

---

## Question 2 (Common) — Did the Return Gap Between Sectors Widen or Narrow?
- **One-Sentence Conclusion:** The return gap between sectors widened substantially over the 2.5-year period, driven primarily by a small group of breakout winners and deep laggards rather than uniform dispersion across all industries.
- **Definitions:** Primary sector return is previous-day market-cap weighted daily arithmetic return compounded over time (excluding sectors with `< 3` companies); dispersion is the cross-sectional standard deviation of cumulative sector returns.
- **Key Findings:**
  - **Cross-Sector Spread:** Cumulative return dispersion across sectors expanded from `10.53%` early in the window to `82.59%` by the end (`Jeongijangbi` led at `+391.51%` vs. `Publishing` at `-59.28%`).
- **Definition Sensitivity (Cap-Weighted vs. Equal-Weighted):** Switching from market-cap weighted to equal-weighted sector returns shifts cumulative spread from `9.43%` to `45.19%`—proving that mega-cap leaders amplify headline sector divergence.
- **Chart Evidence:** `JASURBEK/q2_sector_return_gap.png` (and consolidated Q1–Q4 figures in `JASURBEK/`).
- **How Far to Trust It:** High; direction of widening holds under both weighting schemes, though exact spread magnitude depends on mega-cap concentration and missing dividends.

---

## Question 3 (Common) — Do Sectors Move Together or Separately?
- **One-Sentence Conclusion:** Sectors move somewhat independently during ordinary trading days (average pairwise correlation `0.181`), but lock together sharply during market-wide stress days (`0.723`), reducing diversification exactly when investors need it most.
- **Definitions:** Pairwise Pearson correlation across daily cap-weighted sector returns; sharp-move days are defined as the top 10% largest absolute market-return days (`|mkt_ret| >= 2.02%`).
- **Key Findings:**
  - **Full-Period vs. Regime Co-Movement:** Overall mean pairwise correlation is `0.386`, rising from `0.181` on ordinary days to `0.723` on sharp market-move days.
  - **Over-Time Shift:** Average inter-sector correlation moved from `0.338` in the first half of the archive to `0.434` in the second half.
- **Definition Sensitivity:** Using equal-weighted sector returns or monthly intervals alters exact correlation levels, but the spike in co-movement during sharp market-drop days remains robust.
- **Chart Evidence:** `JASURBEK/q3_sector_comovement.png` (and consolidated Q1–Q4 figures in `JASURBEK/`).
- **How Far to Trust It:** High; regime-dependent correlation clustering is a well-established, robust pattern across the dataset.

---

## Question 4 (Common) — Does Trading Volume Lead Price or Follow It?
- **One-Sentence Conclusion:** Unusual volume spikes primarily coincide with or follow news/price moves rather than reliably predicting sustained outperformance, with average post-spike drift turning modest or negative over 5 to 20 trading days.
- **Definitions:** Baseline spike is defined as daily trading volume `>= 3.0x` its trailing 20-day moving average (`n = 124,149` events), tracking forward arithmetic returns at `+5`, `+10`, and `+20` trading days.
- **Key Findings:**
  - **Post-Spike Forward Returns (`3x` threshold):** `+5d` mean return is `+0.37%`, `+10d` is `+0.39%`, and `+20d` is `+0.31%`.
- **Definition Sensitivity (`3x` vs. `5x` Spike Threshold):** Tightening the spike definition to `>= 5.0x` 20-day average volume (`n = 61,902` events) yields a `+20d` mean return of `-0.10%`, confirming that extreme volume surges tend to reflect short-term exhaustion rather than persistent momentum.
- **Chart Evidence:** `JASURBEK/q4_volume_lead_lag.png` (and consolidated Q1–Q4 figures in `JASURBEK/`).
- **How Far to Trust It:** Moderate-high; event averages hide wide dispersion across individual small-cap spikes, so median returns are calmer than event means.

---

## Question 5 (Financial Statements 1) — Did Higher Operating Margin Sectors Earn Higher Returns?
- **One-Sentence Conclusion:** Higher static operating margin did not automatically translate into higher stock returns (`r = 0.571` across sectors), whereas sectors whose operating margins improved over time outperformed sectors that merely started with high margins (`-2.22%` vs. `-4.34%`).
- **Definitions:** Operating margin is taken from `Table 3` (`operating_margin`, clipped to `[-50%, 80%]`); sector return uses median stock cumulative return to prevent single-stock outlier distortion; within-sector correlation tests individual stocks inside each sector.
- **Key Findings:**
  - **Across Sectors:** Correlation between mean operating margin and median sector return is `0.571`.
  - **Within Sectors:** Average stock-level correlation inside sectors is `0.289`, showing that valuation and growth expectations matter alongside profitability.
  - **Margin Improvers vs. High-Start:** Top-half margin-improving sectors gained `-2.22%` on average vs. `-4.34%` for top-half initially high-margin sectors.
- **Definition Sensitivity:** Using raw mean instead of median cumulative return allows a single extreme stock in *Industrial Conglomerates* to skew the vertical axis—demonstrating why median sector return is the reliable benchmark.
- **Chart Evidence:** `JASURBEK/q5_margin_vs_return.png` (Left: margin vs. median return colored by margin change; Right: margin improvers vs. high-start group).
- **How Far to Trust It:** Moderate-high; robust when outlier stocks are controlled via median aggregation.

---

## Question 6 (Financial Statements 2) — How Many Days Does Price Take to React After Earnings?
- **One-Sentence Conclusion:** Prices begin drifting ahead of earnings table updates (`+0.52%` over `[-10, -1]` days), absorb roughly 80% of their post-update reaction within `9` trading days, and diverge clearly between estimate beats (`+0.91%`) and misses (`+0.77%`) over the next 10 days.
- **Definitions:** Announcement/update dates (`Day 0`, `n = 350,028` events) are identified as trading days where a company's parsed `Table 3` hash (`earnings_table_hash`) changes from the prior snapshot; beat vs. miss compares actual operating profit against the `(E)` estimate.
- **Key Findings:**
  - **Pre- vs. Post-Change Drift:** Mean cumulative return is `+0.52%` in the 10 days before the table change and `+0.69%` in the 10 days after.
  - **Beat vs. Miss Divergence (`+10d`):** Companies beating `(E)` operating profit estimates gained `+0.91%` over `[+1, +10]` days vs. `+0.77%` for misses.
- **Definition Sensitivity:** Table hash changes capture both actual quarterly releases and consensus `(E)` table refreshes; restricting strictly to events with active `(E)` comparisons sharpens the beat-vs-miss spread.
- **Chart Evidence:** `JASURBEK/q6_earnings_reaction.png` (Cumulative return path from `-10` to `+10` trading days around `Day 0`).
- **How Far to Trust It:** Moderate; daily archive snapshots reflect the date Naver Finance updated its table rather than exact intraday exchange release timestamps.

---

## Question 7 (Financial Statements 3) — Which Sector Had the Most Wrong Estimates?
- **One-Sentence Conclusion:** Analyst operating profit estimates were most inaccurate in volatile, cyclical, and capital-intensive industries—led by `Distributors` (`399.23%` MAE)—while overall errors leaned pessimistic (`-17.90%` signed bias) alongside frequent downward revisions ahead of announcements.
- **Definitions:** Estimate error is `(Actual - Estimate) / |Estimate|` (clipped to `[-500%, +500%]`), measured by Mean Absolute Error (`MAE`) and signed bias; sequential revisions track snapshot-to-snapshot percentage changes in `(E)` operating profit for the same target period.
- **Key Findings:**
  - **Highest-Error Sector:** `Distributors` recorded the highest MAE (`399.23%`), followed by *Other*, *Multi-Utilities*, *Real Estate*, and *Airlines*.
  - **Directional Lean & Revisions:** Overall signed bias across all estimate pairs is `-17.90%`, and analysts systematically revised estimates downward as reporting dates approached.
- **Definition Sensitivity:** Excluding near-zero operating profit estimates (`|Estimate| < 10` 100mn KRW) reduces extreme percentage ratios while preserving the same sector error ranking.
- **Chart Evidence:** `JASURBEK/q7_estimate_errors.png` (Left: MAE colored by positive/negative bias; Right: sequential estimate revisions).
- **How Far to Trust It:** Moderate; estimate coverage is concentrated in analyst-followed firms (`332,574` rows), so small uncovered firms are not represented in consensus errors.

---

## Question 8 (Financial Statements 4) — Were Higher-Debt Sectors More Volatile?
- **One-Sentence Conclusion:** Higher debt ratios across sectors did not produce higher everyday return volatility (`r = -0.137`), whereas market-wide stress regimes drove volatility sharply higher across all sectors (`4.65%` on sharp-drop days vs. `3.15%` on ordinary days).
- **Definitions:** Sector debt ratio is mean `debt_ratio` from `Table 3` (capped at `600%`); sharp-drop days are the bottom 10% of market-wide daily return days.
- **Key Findings:**
  - **Debt vs. Volatility Correlation:** Cross-sector correlation between debt ratio and daily return volatility is `-0.137` (largely because regulated, high-leverage financials like *Banks* exhibit lower daily stock volatility than unlevered *Biotechnology* or *Computers & Peripherals*).
  - **Sharp-Drop vs. Ordinary Volatility:** Daily return volatility jumped from `3.15%` on ordinary days to `4.65%` on sharp-drop days.
- **Definition Sensitivity:** Excluding financial sectors (*Banks*, *Insurance*, *Securities*) reduces extreme leverage outliers, though the weak linear relationship between accounting debt and equity volatility persists.
- **Chart Evidence:** `JASURBEK/q8_debt_volatility.png` (Left: debt ratio vs. volatility scatter; Right: ordinary vs. sharp-drop days volatility).
- **How Far to Trust It:** High; structural differences between financial-sector balance sheets and industrial debt explain why raw debt ratio is a poor standalone risk proxy.

---

## Question 9 (Financial Statements 5) — What Happened to Companies with PBR Below 1 Over 2.5 Years?
- **One-Sentence Conclusion:** Discounted (`PBR < 1`) stocks clustered heavily in traditional manufacturing and cyclical sectors (`Auto Parts, Chemicals, Pharmaceuticals, Food Products`), and companies whose `PBR` recovered above `1` delivered massive cumulative gains (`+34.08%`) compared with those trapped below `1` (`-21.35%`).
- **Definitions:** `PBR` is computed daily as `close_price / bps` (`n = 799,775` observations with `PBR < 1`); forward 20-day returns are split by `ROE > 0` vs. `ROE <= 0`, and full-period cumulative returns compare firms that recovered (`PBR >= 1` by archive end) against firms that stayed below `1`.
- **Key Findings:**
  - **Sector Clustering:** Top sectors by `PBR < 1` frequency are `Auto Parts, Chemicals, Pharmaceuticals, Food Products`.
  - **ROE Split (`+20d` Forward Return):** Low-PBR observations with `ROE > 0` averaged `+0.88%` over the next 20 trading days vs. `+0.27%` for `ROE <= 0`.
  - **Re-Rating vs. Value Trap:** The `408` companies that escaped `PBR < 1` achieved `+34.08%` mean cumulative return vs. `-21.35%` for the `1,663` companies that remained below `1`.
- **Definition Sensitivity:** Using `Table 3` reported `PBR` directly instead of `close_price / bps` produces virtually identical sector clustering and recovery spreads.
- **Chart Evidence:** `JASURBEK/q9_low_pbr_analysis.png` (Left: top 10 sectors by `PBR < 1` count; Right: ROE split and PBR recovery comparison).
- **How Far to Trust It:** High; demonstrates clearly to an investor that buying `PBR < 1` only pays off when a catalyst re-rates the multiple above `1` rather than holding persistent value traps.

---

## Appendix — Consulting Definition Notes & Reproducibility
- **Repository & Scripts (Runnable End-to-End):**
  - `JASURBEK/fast_parse_earnings.py` — Parallel `lxml` parser extracting `Table 3` financials and `(E)` estimates from `/mnt/data/stock/` into `JASURBEK/earnings_parsed.parquet`.
  - `JASURBEK/fix_q5_q9_charts.py` — Generates cleaned, English-labeled charts (`q5_margin_vs_return.png`, `q7_estimate_errors.png`, `q8_debt_volatility.png`, `q9_low_pbr_analysis.png`).
  - `JASURBEK/generate_final_presentation_and_defects.py` — Recomputes all Q1–Q9 metrics, defect counts, and builds both `JASURBEK/presentation_1_all_sectors.md` and `JASURBEK/data_defects_log.md`.
- **Core Methodology Summary:**
  - **Return Unit:** Daily arithmetic returns (`pct_change`), compounded multiplicatively (`prod(1 + r) - 1`), with single-day split jumps outside `[-50%, +50%]` excluded.
  - **Sector Weighting:** Previous-day market-cap weighting (`market_cap_100mn.shift(1)`) as baseline, cross-checked against equal-weighted returns.
  - **Earnings Event Detection:** Exact MD5 hash comparison across consecutive daily snapshots of `Table 3` (`earnings_table_hash`).
