# Aurspire Demo

**How does BTC look before and after its behavior changes?**

The **BTC Transmission Index** is a score from 0 to 1. I use it like a thermometer: when it jumps, I look at the market and at my strategy again. It does not say where BTC goes next.

## Before and after, 12 times

![BTC 14 days before and 14 days after 12 large score changes](figures/btc_before_after.png)

Each picture shows BTC 14 days before and 14 days after a large score change. The orange dot is the day of the change.

- **A strong rise stops.** March 2023, March 2024 and April 2025.
- **A fall starts or continues.** June 2022 and November 2025.
- **The direction turns.** September 2021 and January 2026.
- **Not much happens.** November 2023.

I did not select the best-looking cases. The dates are the largest daily score change in each half-year since 2021 with complete prices.

BTC moved **2.9%** on the average alert day, and **1.9%** on other days. So the score often jumps when something happens. What comes after is different each time, and that is why I look and do not predict.

## The full history

![BTC close and Transmission Index history](figures/btc_score_history.png)

The orange points are alert days, when the score changed much more than usual.

## Try it

- Live answers for BTC, stocks, gold and the dollar: [aurspire.com](https://www.aurspire.com)
- The scores and prices behind these pictures: [data](data/README.md)

To draw the pictures again:

```bash
python -m pip install pandas numpy matplotlib
python explore_data.py
python before_after.py
```

For research only. Not financial advice.
