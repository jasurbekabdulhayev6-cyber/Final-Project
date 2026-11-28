# Raw Data Presentation (HOMAKI NATIJALAR)

---

## Question 1: Top Companies & Market Cap (Raw)

![Question 1 Raw](Question_1_real.png)

---

## Question 2: Sector Dispersion & Spread (Raw)

![Question 2 Raw](Question_2_real.png)

---

## Question 3: Sector Correlation & Co-Movement (Raw)

![Question 3 Raw](Question_3_real.png)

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