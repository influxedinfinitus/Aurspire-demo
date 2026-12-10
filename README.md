# Aurspire Demo

Aurspire is a research project for exploring changes in market structure, examining how strategies behaved around those changes, and evaluating portfolios against your constraints.

I run the **Transmission Index** to detect changes in BTC market behavior and decide when to reevaluate my strategies. A sharp change in the score gives me a point in time to investigate. I want to know whether the behavior my strategy relied on still holds.

This repo shares a data export so you can clone it, run your own tests, and see what the score captures under your own definitions and baselines.

## Dataset

The [CSV export](./risk_signals_anonymized.csv) contains the historical Transmission Index from Aurspire's turbulence coupling series.

| Column | Description |
| --- | --- |
| `date` | Timestamp recorded on the source row, in UTC. In some rows it differs from the date of the associated close. |
| `transmission index` | Raw score for the row. |
| `close` | Close associated with the score in the source export. |

The export spans **2019-12-30 through 2026-12-03**. There are **34 missing UTC dates** in that span and several dates have multiple records. I'm still working on recovering the missing data. Keep gaps visible when testing changes between consecutive days.

Two rows in this snapshot came from other assets. The example below excludes them for BTC-only research.

## Load and test it

Clone or download the repo and run this from its root with pandas installed.

```python
import pandas as pd

data = pd.read_csv("risk_signals_anonymized.csv", dtype={"close": str})
data["date"] = pd.to_datetime(data["date"], format="mixed", utc=True)

other_asset_rows = (
    (data["date"].eq(pd.Timestamp("2026-06-16", tz="UTC")) & data["close"].eq("134.710007"))
    | (data["date"].eq(pd.Timestamp("2026-07-01", tz="UTC")) & data["close"].eq("198.71000671"))
)
btc = data.loc[~other_asset_rows].sort_values("date").copy()
btc["close"] = pd.to_numeric(btc["close"])
print(btc.tail())
```

One test you can run is to mark large score changes and compare the price paths that follow with paths from dates that had similar conditions beforehand. Try several time windows and check whether the result holds under your choice of baseline. If you join the export to an external BTC price series, verify which close each score row refers to before comparing dates.

## As-of runs

Aurspire also uses **as-of runs** to evaluate the score at a specific cutoff using the data available up to that point. That matters when the question is what I could have known before deciding to review a strategy.

This CSV is a historical snapshot. It includes backfilled rows and omits publication timestamps. Use it to explore historical relationships. To test when an alert could actually have been acted on, use an as-of record with a verified availability timestamp.

For research only. Not financial advice.
