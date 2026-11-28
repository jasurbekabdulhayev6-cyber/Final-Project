# Financial Statement Analysis (Q5–Q9) — Complete Results (English)

## Q5: Operating Margin vs. Cumulative Return
- **Sector-level correlation (mean operating margin vs. cumulative return):** `0.0201`
- **Within-sector mean correlation (stocks inside each sector):** `0.0709` (`39/57` sectors positive)
- **Margin-improving sectors vs. initially high-margin sectors (mean cumulative return):** `42903876364142111335756142185849442707126137763933870743881935814389836047246392947371715592192.00%` vs. `2945932.98%`
- **Chart & Color Guide (`JASURBEK/q5_margin_vs_return.png`):** Red = margin improved over period; Blue = margin declined.

## Q6: Earnings Announcement Reaction (-10d to +10d) & Beat vs. Miss
- **Detected earnings table change events:** `350,028`
- **Cumulative return (-10 days before vs. +10 days after change):** `1.18%` vs. `0.85%`
- **Approximate reaction completion window (80% of post-10d absolute move):** `9` trading days
- **Beat vs. Miss (+10d cumulative return):** `0.94%` vs. `0.76%`
- **Chart & Color Guide (`JASURBEK/q6_earnings_reaction.png`):** Red solid line = cumulative return path; Black dashed line = table change date (Day 0).

## Q7: Estimate Errors & Revisions by Sector
- **Overall Mean Absolute Error (MAE):** `71.02%`
- **Overall Signed Bias (Actual vs. Estimate):** `-17.90%`
- **Mean sequential estimate revision:** `-0.15%`
- **Top error sectors (by MAE):**
  - `Distributors`: MAE `399.23%`, Signed Bias `-399.23%`, Mean Revision `0.00%` (`n=65)
  - `Other`: MAE `225.50%`, Signed Bias `33.88%`, Mean Revision `-0.65%` (`n=593)
  - `Multi-Utilities`: MAE `193.32%`, Signed Bias `111.52%`, Mean Revision `-0.10%` (`n=591)
  - `Real Estate`: MAE `147.90%`, Signed Bias `-55.26%`, Mean Revision `0.54%` (`n=870)
  - `Airlines`: MAE `143.27%`, Signed Bias `-30.99%`, Mean Revision `-0.77%` (`n=3807)
- **Chart & Color Guide (`JASURBEK/q7_estimate_errors.png`):** Red bars = positive signed bias (`Actual > Estimate`); Blue bars = negative signed bias (`Actual < Estimate`).

## Q8: Debt Ratio vs. Return Volatility
- **Sector debt-to-volatility correlation:** `-0.1836`
- **Sharp-drop days vs. ordinary days daily return volatility:** `9.68%` vs. `7.22%`
- **Chart & Color Guide (`JASURBEK/q8_debt_volatility.png`):** Blue circle = all days volatility; Red triangle = sharp-drop days volatility; Green square = ordinary days volatility.

## Q9: PBR < 1 Over the 2.5 Years
- **Total PBR < 1 observations:** `799,775`
- **Top clustering sectors:** `Auto Parts, Chemicals, Pharmaceuticals, Food Products, Textiles, Apparel, Footwear & Luxury Goods`
- **Positive ROE vs. Negative ROE 20-day forward return (when PBR < 1):** `1.93%` vs. `6.32%`
- **Recovered PBR stocks (`408`) vs. Persistently low PBR stocks (`1663`) mean cumulative return:** `67.33%` vs. `9.87%`
- **Chart & Color Guide (`JASURBEK/q9_low_pbr_analysis.png`):** Purple bars = count of observations where PBR < 1.
