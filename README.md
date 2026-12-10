# Aurspire Demo

Aurspire explores changes in market behavior, how strategies behave around them, and whether a portfolio still fits its constraints. I run the **BTC Transmission Index** to notice when market behavior may have changed and to decide when to reevaluate a strategy. The score does not say which direction BTC will go next.

This repository publishes the score and its associated close so you can inspect the episodes and test your own ideas. The charts and derived CSVs can be rebuilt locally.

## Data

The [source export](data/risk_signals_git.csv) has three columns, `date`, `transmission index`, and `close`. It contains the historical turbulence coupling score from 2019-12-30 through 2026-12-03. It has **34 missing UTC calendar dates**, plus three dates with conflicting BTC records. I am working on recovering the missing rows. Two non-BTC records also appear in this export. The script identifies them by their known date and close, then excludes the three ambiguous BTC dates. The script retains a negative score present in the public export as raw data.

The `date` is the timestamp stored on the score row. Some historical rows label a close from the preceding day. This export omits publication timestamps, and many source rows were backfilled. Check the relationship between row dates and closes before joining to a separate price feed. These charts describe historical sequences, not when a live signal was available.

## Explore the score

![BTC close and Transmission Index history](figures/btc_score_history.png)

The dashed line marks **0.60 on the Transmission Index** as a reference level. It is a score level, distinct from the `transition_probability` field in the original source data. The public CSV contains only the index and its associated close. The orange markers identify daily score changes above the **90th percentile of the preceding 365 calendar days**, with at least 120 preceding observations. The threshold uses prior data. A gap prevents a change from being computed across missing or ambiguous dates.

![Distribution of 1, 7, and 14 day absolute score changes](figures/btc_swing_distributions.png)

A one day jump, a sustained change over a week, and a score that swings back all look different when the observation window changes. The [daily derived data](data/results/btc_daily_derived.csv) includes signed and absolute changes at 1, 7, and 14 days, the seven day score range, the seven day range of daily changes, and the trailing alert threshold. The [swing episodes](data/results/btc_swing_episodes.csv) group consecutive alert days and record the largest daily step in each group. The [yearly summary](data/results/btc_yearly_summary.csv) shows how the score and alert counts differ by year.

In this snapshot the script finds **260 alert days in 200 consecutive alert episodes**. These are descriptive alerts. Consecutive overlapping windows represent the same underlying activity, so they should not be interpreted as independent trials.

![Four BTC episodes on daily timelines](figures/btc_swing_examples.png)

The episodes illustrate why I want the full price path alongside the score.

| Marked close | What the rows show |
| --- | --- |
| 2022-04-21 | The score fell from about 0.49 to 0.07, rebounded to 0.66 the next day, and BTC continued falling. |
| 2024-03-04 | The score jumped from about 0.09 to 0.90 after a strong advance. BTC continued higher briefly, then retraced. |
| 2025-09-09 | The score fell from about 0.81 to 0.25 and rebounded the following day. BTC rallied for a week, then retraced. |
| 2025-05-20 | BTC's advance faded over the following two weeks while the score moved only about 0.02 on the marked day. |

These cases suggest questions to investigate. Does a move persist or reverse? Did the BTC path start changing before the score moved? Does the relationship hold against dates with similar preceding price behavior? The data here does not establish a reliable forecast or a strategy improvement.

## Reproduce

Install Python with pandas, NumPy, and Matplotlib. Run this at the repository root.

```bash
python -m pip install pandas numpy matplotlib
python explore.py
```

The script reads only `data/risk_signals_git.csv` and writes the CSVs to `data/results/` and PNGs to `figures/`. Derived columns containing `next` use future prices for retrospective analysis. They must never be treated as information available at the marked date.

## As-of research

Aurspire also runs the score **as of a specified cutoff**, using the data available at that time. Those runs are the basis for asking when a trader could actually review a strategy. This public snapshot supports exploration of recorded score and price sequences. A live decision test needs the original availability timestamps and verified causal calculations.

For research only. Not financial advice.
