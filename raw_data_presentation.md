# Raw Data Presentation (HOMAKI NATIJALAR)

Charts built from available raw logs and non-empty tables, with simple conclusions.

---

## Question 1: Top Companies & Market Cap (Raw)

![Question 1 Raw](Question_1_real.png)

**Simple Conclusion:** We checked big companies and top-30 list changes. In the log, 29 companies stayed in the top 30, 1 new company came in, and 1 left. Some CSV tables had missing or empty rows, so full cap numbers were limited.

---

## Question 2: Sector Dispersion & Spread (Raw)

![Question 2 Raw](Question_2_real.png)

**Simple Conclusion:** We checked how much sectors move apart each month and over time. In the earlier run, average monthly dispersion came out as nan because some values were missing. Where data was present, we compared sector lines and spread.

---

## Question 3: Sector Correlation & Co-Movement (Raw)

![Question 3 Raw](Question_3_real.png)

**Simple Conclusion:** We checked how sectors move together on normal days and big move days. Some correlation cells or extreme-day numbers were missing (N/A), while available sector pairs showed how strongly groups move together.

---

## Question 4: Volume and Price Lead-Lag (Raw)

![Question 4 Raw](Question_4_real.png)

**Simple Conclusion:** We checked if big trading volume happens before or after price changes. We tested companies in the dataset, and 0 companies showed a strong p < 0.05 link in that run. Most volume and price moves happened without a strong lag signal.

---

## Question 5: Earnings Reaction Timing (Raw)

![Question 5 Raw](Question_5_real.png)

**Simple Conclusion:** We checked stock returns before, on, and after earnings news. The raw snapshot files did not have full earnings dates and event tables. Because of that, no valid event-window result could be calculated.

---

## Question 6: Forecast Errors (Raw)

![Question 6 Raw](Question_6_real.png)

**Simple Conclusion:** We checked the difference between expert forecasts and real results. The raw files did not include analyst forecast columns. So we could not measure real forecast errors yet.

---

## Question 7: Profit Margin and Stock Return (Raw)

![Question 7 Raw](Question_7_real.png)

**Simple Conclusion:** We checked if higher profit margin brings higher stock return. The raw snapshot tables did not have operating margin data for companies. Therefore, no real profit-margin regression was found.

---

## Question 8: Debt and Price Change (Volatility) (Raw)

![Question 8 Raw](Question_8_real.png)

**Simple Conclusion:** We looked at company debt and how much prices jump up and down. Raw snapshot files did not have full balance-sheet debt numbers. So there were 0 sector regressions from real debt data.

---

## Question 9: Low Price-to-Book (PBR < 1) (Raw)

![Question 9 Raw](Question_9_real.png)

**Simple Conclusion:** We checked stocks with low price compared to book value (PBR < 1). The raw snapshot files did not have full book value or PBR columns. Thus, no real PBR < 1 return test was completed.

---

## Overall Conclusion

This report shows what data is really in the raw files and logs. Basic market and log checks work, while several financial columns (earnings, forecast, margin, debt, PBR) are missing in the raw snapshots. With complete financial tables, Questions 5 to 9 can produce full numeric results.
