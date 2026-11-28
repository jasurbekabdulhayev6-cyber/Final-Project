# Presentation 1: All Sectors — Korean Stock Market (About 2.5 Years)

## Archive Overview
We read `2,402,780` daily stock rows across `4,836` companies and `88` English sectors (`2024-03-27` to `2026-09-02`, `591` trading days), plus `1,553,195` earnings table rows. Each question below gives a clear plain-English explanation, how we measured it and why, stacked charts with clear meanings, a trust note, and a simple summary. (All data defects are documented separately in `JASURBEK/data_defects_log.md`.)

---

## Summary of All Questions (Q1–Q9)
1. **Q1 (Market-Cap Ranking):** Top big companies mostly stayed near the top (`21` of 30 stayed in the Top 30), while smaller and mid-size companies moved up and down much more.
2. **Q2 (Sector Return Gap):** The return gap between sectors became wider over the 2.5 years, and a few strong sectors created most of that gap.
3. **Q3 (Sector Co-Movement):** On normal days sectors move more on their own (`0.18`), while on big market-move days they move together much more strongly (`0.72`).
4. **Q4 (Trading Volume):** A big jump in trading volume mostly happens with news or price moves and does not promise strong gains over the next 5, 10, or 20 days.
5. **Q5 (Operating Margin vs. Return):** Having a high profit margin from the start did not guarantee higher returns (`0.57` link), but sectors whose margin improved over time gained more (`-1.28%` vs. `-4.54%`).
6. **Q6 (Earnings Reaction):** Prices often start moving before the earnings table changes (`+0.52%` in 10 days before) and keep reacting over the next 10 days (`+0.69%` after), differing between estimate beats (`+0.91%`) and misses (`+0.77%`).
7. **Q7 (Estimate Errors):** Profit estimates were most off in changeable or heavy sectors—led by `Distributors` (`399.23%` average error)—and overall errors leaned slightly below estimates (`-17.90%`).
8. **Q8 (Debt vs. Volatility):** Higher debt did not always mean bigger daily price swings (`-0.17` link), but big market-drop days made swings jump sharply for everyone (`4.65%` vs. `3.15%`).
9. **Q9 (Low PBR < 1):** Cheap-looking stocks (`PBR < 1`) clustered most in traditional goods and industry sectors (`Auto Parts, Chemicals, Pharmaceuticals, Food Products`), and companies that moved back above `1` earned much more (`+34.08%`) than those that stayed below `1` (`-21.35%`).

---

## Question 1: How Much Did Market-Cap Ranking Change Over 2.5 Years?
- **Simple Summary:** Over the 2.5-year period, the biggest companies at the top of the market stayed mostly in the same place (`21` out of 30 stayed in the Top 30). At the same time, smaller and medium-sized companies changed rank much more often as business results and investor interest shifted. New companies that entered the Top 30 came from sectors like `Electronic Equipment & Instruments, Oil & Gas, Semiconductors & Semiconductor Equipment, Industrial Conglomerates`, showing that fresh winners do break into the top group over time.
- **How We Defined It (And Why):** We ranked companies by their average market value over the first 5 trading days and the last 5 trading days so a single day's price jump would not distort the ranking. We used average absolute spot changes (`|new rank - old rank|`) to measure how strongly each sector's companies moved up or down the ladder.
- **Chart Proof:**
  - ![Q1A Top 30 Retention](q1a_top30_retention.png) — *This chart shows how many of the initial Top 30 companies stayed in the Top 30 (green) versus how many new companies entered the Top 30 (blue) after 2.5 years.*
  - ![Q1B Sector Rank Moves](q1b_sector_rank_moves.png) — *This chart shows which sectors had the biggest average rank movement (orange) across their companies over the 2.5 years.*
- **Trust & Sensitivity Note:** Checking the Top 50 instead of Top 30 gives `37` out of 50 staying in the top group, confirming that top mega-caps are steady. Delisted or newly listed firms near the start or end dates can shift lower ranks slightly.

---

## Question 2: Did the Gap in Returns Between Sectors Widen or Narrow?
- **Simple Summary:** The return gap between sectors became clearly wider over the 2.5 years. Rather than every sector growing at a similar pace, a small group of leading sectors gained far more while weaker sectors lagged behind, making sector choice much more important.
- **How We Defined It (And Why):** We built daily sector returns weighted by each company's market value from the day before (for sectors with at least 3 companies), following the standard logic of size-weighted market indexes. We measured the gap over time using the spread (standard deviation) of sector total returns and compared it against equal-weighted company returns to see how much big firms drove the gap.
- **Chart Proof:**
  - ![Q2A Sector Gap Over Time](q2a_sector_gap_over_time.png) — *This chart shows how the return gap between sectors grew from start to end using size-weighted returns (blue solid line) compared with equal-weighted returns (red dashed line).*
  - ![Q2B Top 6 Sectors](q2b_top6_sectors.png) — *This chart highlights the top 6 sectors (green) that achieved the highest total returns and pulled the upper side of the return gap outward.*
- **Trust & Sensitivity Note:** Switching from size-weighted to equal-weighted returns changes the exact gap size, but the gap still widened over time. Cash dividends are not in closing prices, so high-dividend sectors have slightly lower measured price returns.

---

## Question 3: Do Sectors Move Together or Separately?
- **Simple Summary:** On normal trading days, different sectors often move partly on their own (`0.18` average link), which gives some balance when holding different industries. However, on days with big market moves, sectors move together much more strongly (`0.72` average link), meaning big market swings push almost everything in the same direction.
- **How We Defined It (And Why):** We measured the average correlation between daily sector returns across the full period (`0.38`), on normal days, and on the top 10% biggest market-move days so we could separate everyday behavior from stress or big-swing days. We also tracked a 30-day rolling average to see how the link changed over time.
- **Chart Proof:**
  - ![Q3A Regime Correlation](q3a_regime_correlation.png) — *This chart compares how strongly sectors move together on normal days (green), big market-move days (red), and all days combined (blue).*
  - ![Q3B Rolling Correlation](q3b_rolling_correlation.png) — *This chart shows how the average link between sectors (purple) rose and fell across time during different market periods.*
- **Trust & Sensitivity Note:** Changing the 30-day window or the 10% big-move threshold changes exact numbers a little, but big market moves consistently pull sectors closer together.

---

## Question 4: Does Trading Volume Lead Price or Follow It?
- **Simple Summary:** A big jump in trading volume usually happens together with news or a sudden price move—it does not reliably lead to strong price gains over the next 5, 10, or 20 trading days. After a big volume day, average future returns are small or mixed, so high volume alone is not a guarantee of higher prices later.
- **How We Defined It (And Why):** We defined a volume spike as daily trading volume at least `3x` higher than a stock's own past 20-day average (and `5x` in a stricter check) so we compare each stock against its own normal trading level. We then measured average price changes `5`, `10`, and `20` trading days after the spike.
- **Chart Proof:**
  - ![Q4 Volume Lead and Lag](q4_volume_lead_lag.png) — *This chart compares average price changes 5, 10, and 20 trading days after a `3x` volume jump (blue) versus a stricter `5x` volume jump (orange).*
- **Trust & Sensitivity Note:** Both `3x` and `5x` volume jumps show modest or mixed average returns afterward; a few big winners can lift averages, while many spikes fade quickly.

---

## Question 5: Did Sectors with Higher Operating Margins Also Have Higher Stock Returns?
- **Simple Summary:** Having a high operating profit margin did not automatically give higher stock returns (`0.57` link across sectors). Instead, sectors where profit margins improved over time earned higher returns (`-1.28%`) than sectors that simply started with a high margin (`-4.54%`).
- **How We Defined It (And Why):** We took operating margin from the company financial table and used the middle (median) stock return in each sector so one extreme stock could not pull the whole sector up or down. We also compared sectors whose profit margin improved from early to late observations against sectors that started with high margins.
- **Chart Proof:**
  - ![Q5A Margin vs Return Scatter](q5a_margin_vs_return_scatter.png) — *This chart plots each sector's average profit margin against its typical stock return, colored from blue (margin fell) to red (margin rose).*
  - ![Q5B Margin Improvers vs High Start](q5b_margin_improvers_vs_high.png) — *This chart compares average returns of sectors whose profit margin improved (red) against sectors that started with high margins (blue).*
- **Trust & Sensitivity Note:** Using a simple average instead of the middle (median) return lets one extreme stock stretch the vertical scale dramatically; valuation and growth expectations also shape stock returns.

---

## Question 6: After an Earnings Announcement, How Many Days Does It Take for Price to Finish Reacting?
- **Simple Summary:** Stock prices often start moving before the earnings table changes (`+0.52%` in the 10 days before) and keep reacting over the next 10 trading days (`+0.69%` after). When actual profit beats estimates (`+0.91%`) versus misses estimates (`+0.77%`), the 10-day path after the change reflects that surprise.
- **How We Defined It (And Why):** Because the archive saved daily pages, we found the exact days when a company's financial table changed from the previous day and measured cumulative returns over 10 days before and 10 days after. We also split post-change returns into cases where actual operating profit beat vs. missed the `(E)` estimate.
- **Chart Proof:**
  - ![Q6 Earnings Reaction](q6_earnings_reaction.png) — *This chart shows the cumulative price path (red line) from 10 trading days before to 10 trading days after an earnings table update (black dashed line at Day 0).*
- **Trust & Sensitivity Note:** Daily saved snapshots show when the page table updated on the site rather than the exact minute of an exchange announcement, and `(E)` estimates are not available for every company.

---

## Question 7: In Which Sector Were the Estimates Most Wrong?
- **Simple Summary:** Profit estimates were most wrong in sectors with changeable or heavy business conditions, with `Distributors` showing the highest average error (`399.23%`). Across all estimate comparisons, actual profit leaned slightly below estimates (`-17.90%` average signed difference) as estimates were revised before results came out.
- **How We Defined It (And Why):** We measured estimate error as the difference between actual operating profit and the `(E)` estimate relative to the estimate size (using average absolute error for size and signed average for direction). We also tracked how estimates for the same period changed from one snapshot to the next before results were reported.
- **Chart Proof:**
  - ![Q7A Estimate Errors MAE](q7a_estimate_errors_mae.png) — *This chart shows average estimate error size in the top 10 error sectors, colored red when actual profit was higher than estimates and blue when lower.*
  - ![Q7B Estimate Revisions](q7b_estimate_revisions.png) — *This chart shows how estimates for those sectors changed before results came out, with green for upward changes and orange for downward cuts.*
- **Trust & Sensitivity Note:** When expected profit is very close to zero, small number differences can create large percentage errors, and results apply to companies with analyst estimates.

---

## Question 8: Were Sectors with Higher Debt Ratios More Volatile?
- **Simple Summary:** Sectors with higher debt did not always have bigger daily price swings (`-0.17` link). However, on big market-drop days, daily price swings jumped much higher across the market (`4.65%` vs. `3.15%` on normal days).
- **How We Defined It (And Why):** We took debt ratio from the company financial table and measured daily price swing (standard deviation of daily returns) across all days, normal days, and the worst 10% market-drop days so we could see how market stress affects price swings.
- **Chart Proof:**
  - ![Q8A Debt vs Volatility](q8a_debt_vs_volatility.png) — *This chart shows each sector's average debt ratio (capped at 600%) against its everyday price swing (blue dots).*
  - ![Q8B Drop vs Normal Volatility](q8b_drop_vs_normal_volatility.png) — *This chart compares average daily price swings on normal days (green) versus big market-drop days (red).*
- **Trust & Sensitivity Note:** Financial firms and banks naturally carry higher debt ratios than tech or biotech firms, which affects a simple straight-line comparison across industries.

---

## Question 9: What Happened to Companies with PBR Below 1 Over the 2.5 Years?
- **Simple Summary:** Stocks trading below book value (`PBR < 1`) appeared most often in traditional goods and industry sectors (`Auto Parts, Chemicals, Pharmaceuticals, Food Products`). Over the next 20 days, profitable (`ROE > 0`) vs. non-profitable (`ROE <= 0`) low-PBR stocks moved `+0.88%` vs. `+0.27%`, while companies that moved back above `1` earned much more over the full period (`+34.08%`) than those that stayed below `1` (`-21.35%`).
- **How We Defined It (And Why):** We calculated `PBR` as share price divided by book value per share (`BPS`) to see when the market valued a company below its accounting book value. We checked 20-day price moves by profit status (`ROE > 0` vs. `ROE <= 0`) and compared full-period returns between stocks that recovered above `1` and stocks that stayed below `1`.
- **Chart Proof:**
  - ![Q9A Low PBR Sectors](q9a_low_pbr_sectors.png) — *This chart shows the top 10 sectors with the most low-PBR (`< 1`) observations (purple).*
  - ![Q9B Low PBR Outcomes](q9b_low_pbr_outcomes.png) — *This chart compares 20-day returns for profitable (green) vs. non-profitable (red) low-PBR cases and full-period returns for stocks that recovered above 1 (blue) vs. stayed below 1 (gray).*
- **Trust & Sensitivity Note:** A low `PBR` by itself does not guarantee fast gains; strong long-term returns happened mainly when a stock recovered above `PBR >= 1`.

---

## Final Client Takeaway (Simple & Practical Guide for an Investor)
If you are an investor looking at this market over a 2.5-year horizon, here is what this data really means in everyday language:

1. **A cheap price tag (`PBR < 1`) or a busy trading day (`volume spike`) is not enough on its own:** Many traditional companies trade below book value (`PBR < 1`), and some stay cheap for a long time. The biggest gains came when a company's price actually moved back above book value (`PBR >= 1`), not simply from being cheap on paper. In the same way, a sudden jump in trading volume often happens when news is already happening and does not promise strong price gains over the next 1 to 4 weeks.
2. **Improving business strength matters more than just a high starting number:** Sectors where profit margins improved over time did better than sectors that simply started with a high margin. When earnings updates arrive, prices can move both before and after the update depending on whether actual results beat or miss expectations.
3. **Big market days pull almost everyone together:** On ordinary days, sectors often move differently, so choosing the right sector can help. When big market moves or sharp market drops hit, most sectors move together and daily price swings jump sharply—so controlling risk and position size is essential.
4. **How much you can trust this advice:** The main patterns across the 2.5-year archive (`4,836` companies and `591` trading days) are clear and practical, and we kept messy data problems separate so they do not hide the story. Even so, use these results as a helpful guide rather than a fixed rule, because different weighting choices, missing estimates, uncounted cash dividends, and changing market moods can shift exact numbers.
