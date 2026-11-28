# Final Project Presentation for Professor

**Student:** Abdulkhaev Jasurbek Kahramonjon Ugli  
**Department:** Statistics, Jeonbuk National University

---

## Question 1: Top Companies & Market Cap

![Question 1](Question_1.png)

**Simple Conclusion:** We checked big companies and top-30 list changes. In the log, 29 companies stayed in the top 30, 1 new company came in, and 1 left. Some CSV tables had missing or empty rows, so full cap numbers were limited.

---

## Question 2: Sector Dispersion & Spread

![Question 2](Question_2.png)

**Simple Conclusion:** We checked how much sectors move apart each month and over time. In the earlier run, average monthly dispersion came out as nan because some values were missing. Where data was present, we compared sector lines and spread.

---

## Question 3: Sector Correlation & Co-Movement

![Question 3](Question_3.png)

**Simple Conclusion:** We checked how sectors move together on normal days and big move days. Some correlation cells or extreme-day numbers were missing (N/A), while available sector pairs showed how strongly groups move together.

---

## Question 4: Volume and Price Lead-Lag

![Question 4](Question_4.png)

**Simple Conclusion:** We checked if big trading volume happens before or after price changes. We tested companies in the dataset, and 0 companies showed a strong p < 0.05 link in that run. Most volume and price moves happened without a strong lag signal.

---

## Question 5: Earnings Reaction Timing

![Question 5](Question_5.png)

**Simple Conclusion:** We checked stock returns before, on, and after earnings news. The raw snapshot files did not have full earnings dates and event tables. Because of that, no valid event-window result could be calculated.

---

## Question 6: Forecast Errors

![Question 6](Question_6.png)

**Simple Conclusion:** We checked the difference between expert forecasts and real results. The raw files did not include analyst forecast columns. So we could not measure real forecast errors yet.

---

## Question 7: Profit Margin and Stock Return

![Question 7](Question_7.png)

**Simple Conclusion:** We checked if higher profit margin brings higher stock return. The raw snapshot tables did not have operating margin data for companies. Therefore, no real profit-margin regression was found.

---

## Question 8: Debt and Price Change (Volatility)

![Question 8](Question_8.png)

**Simple Conclusion:** We looked at company debt and how much prices jump up and down. Raw snapshot files did not have full balance-sheet debt numbers. So there were 0 sector regressions from real debt data.

---

## Question 9: Low Price-to-Book (PBR < 1)

![Question 9](Question_9.png)

**Simple Conclusion:** We checked stocks with low price compared to book value (PBR < 1). The raw snapshot files did not have full book value or PBR columns. Thus, no real PBR < 1 return test was completed.

---

## Overall Conclusion

We built and ran a 9-question analysis project on Korean stock data. Questions 1 to 4 ran on market and volume data, showing top-30 changes (29 stayed, 1 joined, 1 left), missing/nan dispersion or extreme-day values in some parts, and 0 strong lead-lag links at p < 0.05. Questions 5 to 9 could not give real financial results because the raw snapshot files did not have earnings, forecast, profit margin, debt, or PBR columns. Overall, the code works cleanly, and adding full financial and balance-sheet tables is the next step for Questions 5 to 9.
