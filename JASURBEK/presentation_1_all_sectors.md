# Presentation 1: All Sectors (2.5 Years of Stock Data)

## 1. Archive Read Evidence
- **What we read:** `2,402,780` daily stock rows across `4,836` companies and `90` English sectors (`2024-03-27` to `2026-09-02`, `591` trading days), plus `1,553,195` earnings table rows.
- **How to read this deck:** Each question starts with a simple summary anyone can follow, shows how we measured it, links to its proof chart, and notes how much to trust it. (Full data defect details are in `JASURBEK/data_defects_log.md`.)

---

## Q1. How Much Did Market-Cap Ranking Change Over 2.5 Years?
- **Simple Summary:** Top big companies mostly stayed near the top (`21` of 30 stayed in the Top 30), while smaller and mid-size companies moved up and down much more.
- **How we defined it:** Company size is average market value over the first 5 days vs. the last 5 days; rank move is how many spots a stock moved up or down.
- **Chart Proof:** ![Q1 Market Cap Ranking](q1_market_cap_ranking.png)
- **Trust & Change Check:** Expanding from Top 30 to Top 50 shows the same steady big-company pattern; delisted or new stocks on start/end dates can shift lower ranks slightly.

---

## Q2. Did the Gap in Returns Between Sectors Widen or Narrow?
- **Simple Summary:** The return gap between sectors became wider over the 2.5 years, and a few strong sectors made most of the difference.
- **How we defined it:** Daily sector return uses company size from the day before (compared against equal weight across companies), and the gap is how spread out sector total returns became.
- **Chart Proof:** ![Q2 Sector Return Gap](q2_sector_return_gap.png)
- **Trust & Change Check:** Using equal weight instead of company-size weight changes the exact gap size, but the gap still grew over time.

---

## Q3. Do Sectors Move Together or Separately?
- **Simple Summary:** On normal days sectors move partly on their own (`0.18` average link), but on big market-move days they move together much more (`0.72`).
- **How we defined it:** We measured how closely daily sector returns move together across all days (`0.39`), on the biggest 10% market-move days, and on normal days.
- **Chart Proof:** ![Q3 Sector Co-Movement](q3_sector_comovement.png)
- **Trust & Change Check:** Changing the time window or big-move cutoff shifts the exact number a little, but big market moves always pull sectors closer together.

---

## Q4. Does Trading Volume Lead Price or Follow It?
- **Simple Summary:** A big jump in trading volume mostly happens with news or price moves—it does not promise strong price gains over the next 5, 10, or 20 days.
- **How we defined it:** A volume spike is trading volume at least `3x` (and `5x` in our check) higher than the past 20-day average, followed by price change after `5`, `10`, and `20` trading days.
- **Chart Proof:** ![Q4 Volume Lead and Lag](q4_volume_lead_lag.png)
- **Trust & Change Check:** At `3x` volume, 5/10/20-day average moves are `+0.37%`, `+0.39%`, `+0.31%` (and `-0.10%` at 20 days for `5x`); single big winners can pull averages up.

---

## Q5. Did Sectors with Higher Operating Margins Also Have Higher Stock Returns?
- **Simple Summary:** Having a high profit margin from day one did not guarantee higher stock returns (`0.57` link), but sectors whose profit margin improved did better (`-2.22%` vs. `-4.34%`).
- **How we defined it:** Operating margin comes from the earnings table (`operating profit / revenue` or reported margin), and sector return uses the middle (median) stock return so one extreme stock cannot spoil the picture.
- **Chart Proof:** ![Q5 Operating Margin vs Return](q5_margin_vs_return.png)
- **Trust & Change Check:** Using raw average instead of median return lets one huge outlier pull the chart way up; cash dividends are also not in closing prices.

---

## Q6. After an Earnings Announcement, How Many Days Does It Take for Price to Finish Reacting?
- **Simple Summary:** Prices often start moving before the earnings table changes (`+0.52%` in 10 days before) and keep reacting over the next 10 days (`+0.69%`), especially when results beat (`+0.91%`) or miss (`+0.77%`) estimates.
- **How we defined it:** An earnings update day is when the company's earnings table values change from the day before; we tracked returns 10 days before and 10 days after.
- **Chart Proof:** ![Q6 Earnings Reaction](q6_earnings_reaction.png)
- **Trust & Change Check:** Daily saved pages show when the table changed on the site, not the exact minute of exchange news, and estimate `(E)` data is not available for every firm.

---

## Q7. In Which Sector Were the Estimates Most Wrong?
- **Simple Summary:** Profit estimates were most off in changeable and heavy industries—led by `Distributors` (`399.23%` average error)—and overall errors leaned slightly below estimates (`-17.90%`) as forecasts were cut.
- **How we defined it:** Estimate error compares actual operating profit against the `(E)` estimate, and we also checked how estimates changed before results came out.
- **Chart Proof:** ![Q7 Estimate Errors](q7_estimate_errors.png)
- **Trust & Change Check:** When expected profit is close to zero, small numbers can make percentage errors look very large; only firms with estimates are included.

---

## Q8. Were Sectors with Higher Debt Ratios More Volatile?
- **Simple Summary:** Higher debt across sectors did not mean bigger daily price swings (`-0.14` link), while big market-drop days made price swings jump for everyone (`4.65%` vs. `3.15%`).
- **How we defined it:** Debt ratio comes from the earnings table, and price swing (volatility) is measured on all days, big market-drop days (bottom 10%), and normal days.
- **Chart Proof:** ![Q8 Debt vs Volatility](q8_debt_volatility.png)
- **Trust & Change Check:** Banks and finance firms naturally carry higher debt ratios than tech or biotech firms, which changes simple straight-line comparisons.

---

## Q9. What Happened to Companies with PBR Below 1 Over the 2.5 Years?
- **Simple Summary:** Low-PBR (`< 1`) stocks appeared most in traditional goods and industry sectors (`Auto Parts, Chemicals, Pharmaceuticals, Food Products`), and stocks that moved back above `1` earned much more (`+34.08%`) than stocks that stayed below `1` (`-21.35%`).
- **How we defined it:** `PBR` is price divided by book value per share (`BPS`); we checked 20-day price moves for positive vs. negative `ROE` (`+0.88%` vs. `+0.27%`) and full-period returns for stocks that recovered vs. stayed below `1`.
- **Chart Proof:** ![Q9 Low PBR Analysis](q9_low_pbr_analysis.png)
- **Trust & Change Check:** A low price-to-book tag alone is not a buy signal—real gains came when the stock price recovered above book value (`PBR >= 1`).

---

## Final Client Takeaway (Plain English for Investors)
- **Do not chase big volume alone or buy cheap PBR blindly:** Volume jumps often happen around news without lasting gains, and cheap (`PBR < 1`) stocks only reward investors strongly when business strength pushes their price back up.
- **Watch improving trends and market mood:** Improving profit margins and beating earnings estimates help, while big market drops push most sectors to move together and swing harder.
- **How much to trust this:** The main directions are clear across 2.5 years of data, but exact numbers depend on weight choices, missing estimates, uncounted dividends, and how extreme price jumps are handled.
