"""Rebuild descriptive BTC transmission figures and CSVs from the public export.

Run: python explore_data.py
Requires: pandas, numpy, matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = DATA / "results"
FIGURES = ROOT / "figures"
RESULTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

raw = pd.read_csv(DATA / "risk_signals_git.csv", dtype={"close": str})
raw["date"] = pd.to_datetime(raw["date"], format="mixed", utc=True)
raw["transmission index"] = pd.to_numeric(raw["transmission index"], errors="coerce")
raw["close_number"] = pd.to_numeric(raw["close"], errors="coerce")
# The public CSV has no symbol column. These two rows correspond to other
# assets in the source export; identifying them requires both date and close.
non_btc = (
    (raw.date.eq(pd.Timestamp("2026-06-16", tz="UTC")) & raw.close.eq("134.710007"))
    | (raw.date.eq(pd.Timestamp("2026-07-01", tz="UTC")) & raw.close.eq("198.71000671"))
)
btc = raw.loc[~non_btc].copy()
btc["day"] = btc.date.dt.floor("D")
btc = btc.dropna(subset=["transmission index", "close_number"])
# The source contains multiple conflicting records for four BTC dates. Do not
# invent a winner or manufacture a daily change across those dates.
duplicates = btc.day.duplicated(keep=False)
ambiguous_days = btc.loc[duplicates, "day"].drop_duplicates()
btc = btc.loc[~duplicates].set_index("day").sort_index()
calendar = pd.date_range(btc.index.min(), btc.index.max(), freq="D", tz="UTC")
daily = btc.reindex(calendar)
daily.index.name = "date_utc"
daily = daily.rename(columns={"transmission index": "score", "close_number": "close_btc"})

# A valid window contains every calendar day, including the start day.
daily["score_change_1d"] = daily.score.diff()
daily["abs_score_change_1d"] = daily.score_change_1d.abs()
daily["score_change_7d"] = daily.score.diff(7).where(daily.score.rolling(8).count().eq(8))
daily["abs_score_change_7d"] = daily.score_change_7d.abs()
daily["score_change_14d"] = daily.score.diff(14).where(daily.score.rolling(15).count().eq(15))
daily["abs_score_change_14d"] = daily.score_change_14d.abs()
daily["score_7d_range"] = (
    daily.score.rolling(7, min_periods=7).max()
    - daily.score.rolling(7, min_periods=7).min()
)
daily["daily_change_7d_range"] = (
    daily.abs_score_change_1d.rolling(7, min_periods=7).max()
    - daily.abs_score_change_1d.rolling(7, min_periods=7).min()
)
# Use only past changes for each day's alert threshold.
daily["prior_365d_p90"] = (
    daily.abs_score_change_1d.shift()
    .rolling(365, min_periods=120).quantile(.90)
)
daily["large_daily_swing"] = (
    daily.abs_score_change_1d.ge(daily.prior_365d_p90)
    .where(daily.abs_score_change_1d.notna() & daily.prior_365d_p90.notna())
)
log_price = np.log(daily.close_btc)
log_return = log_price.diff()
for horizon in (7, 14):
    prior_gross = log_return.abs().rolling(horizon).sum()
    future_gross = (
        log_return.abs().shift(-1).iloc[::-1].rolling(horizon).sum().iloc[::-1]
    )
    daily[f"price_efficiency_prior_{horizon}d"] = (
        (log_price - log_price.shift(horizon)) / prior_gross
    ).where(daily.close_btc.rolling(horizon + 1).count().eq(horizon + 1))
    daily[f"price_efficiency_next_{horizon}d"] = (
        (log_price.shift(-horizon) - log_price) / future_gross
    ).where(daily.close_btc.iloc[::-1].rolling(horizon + 1).count().iloc[::-1].eq(horizon + 1))
    daily[f"price_return_next_{horizon}d_pct"] = (
        100 * (daily.close_btc.shift(-horizon) / daily.close_btc - 1)
    ).where(daily[f"price_efficiency_next_{horizon}d"].notna())

# Preserve only observed source dates in the public daily results, plus the
# source date to expose intraday labels and any day/close alignment questions.
output_columns = [
    "date", "score", "close_btc", "score_change_1d", "abs_score_change_1d",
    "score_change_7d", "abs_score_change_7d", "score_change_14d",
    "abs_score_change_14d", "score_7d_range", "daily_change_7d_range",
    "prior_365d_p90", "large_daily_swing",
    "price_efficiency_prior_7d", "price_efficiency_next_7d",
    "price_efficiency_prior_14d", "price_efficiency_next_14d",
    "price_return_next_7d_pct", "price_return_next_14d_pct",
]
daily.loc[daily.score.notna(), output_columns].to_csv(
    RESULTS / "btc_daily_derived.csv", float_format="%.6f"
)

# Group adjacent alert dates into episodes. A single extreme step can be
# present in several overlapping 7-day windows.
alert = daily.large_daily_swing.eq(True)
starts = alert & ~alert.shift(fill_value=False)
episodes = []
for start in daily.index[starts]:
    end = start
    while end + pd.Timedelta(days=1) in daily.index and alert.at[end + pd.Timedelta(days=1)]:
        end += pd.Timedelta(days=1)
    member = daily.loc[start:end]
    peak_day = member.abs_score_change_1d.idxmax()
    row = daily.loc[peak_day]
    episodes.append({
        "episode_start": start, "episode_end": end,
        "peak_day": peak_day, "score_before": daily.score.shift().at[peak_day],
        "score_at_peak": row.score, "score_change": row.score_change_1d,
        "absolute_change": row.abs_score_change_1d,
        "prior_threshold": row.prior_365d_p90,
        "btc_close": row.close_btc,
        "next_7d_return_pct": row.price_return_next_7d_pct,
        "next_14d_return_pct": row.price_return_next_14d_pct,
        "prior_7d_signed_efficiency": row.price_efficiency_prior_7d,
        "next_7d_signed_efficiency": row.price_efficiency_next_7d,
        "prior_14d_signed_efficiency": row.price_efficiency_prior_14d,
        "next_14d_signed_efficiency": row.price_efficiency_next_14d,
        "next_day_score_change": daily.score_change_1d.shift(-1).at[peak_day],
    })
events = pd.DataFrame(episodes)
events.to_csv(RESULTS / "btc_swing_episodes.csv", index=False, float_format="%.6f")
annual = daily.loc[daily.score.notna()].groupby(lambda day: day.year).agg(
    observed_days=("score", "size"),
    median_score=("score", "median"),
    median_daily_abs_change=("abs_score_change_1d", "median"),
    large_swing_days=("large_daily_swing", "sum"),
    median_7d_score_range=("score_7d_range", "median"),
)
annual.index.name = "year"
annual.to_csv(RESULTS / "btc_yearly_summary.csv", float_format="%.6f")

plt.rcParams.update({"figure.facecolor": "#f8fafc", "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})
fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True, layout="constrained")
axes[0].plot(daily.index, daily.close_btc, color="#087e7b", lw=1)
axes[0].set_ylabel("BTC close, USD")
axes[1].plot(daily.index, daily.score, color="#7653a6", lw=.85)
axes[1].scatter(daily.index[alert], daily.score[alert], s=8, color="#c45c34",
                label="Daily swing above trailing 90th percentile")
axes[1].set_ylabel("Transmission Index")
axes[1].legend(loc="upper left", frameon=False, fontsize=8)
fig.suptitle("BTC price and Transmission Index | observed dates")
fig.savefig(FIGURES / "btc_score_history.png", dpi=160)
plt.close(fig)

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
for ax, h in zip(axes, (1, 7, 14)):
    values = daily[f"abs_score_change_{h}d"].dropna()
    ax.hist(values, bins=np.linspace(0, 1, 31), color="#7653a6")
    ax.set_title(f"{h}-day absolute score change")
    ax.set_xlabel("Score points")
    ax.set_ylabel("Observed windows")
fig.suptitle("Score change depends on the observation window")
fig.savefig(FIGURES / "btc_swing_distributions.png", dpi=160)
plt.close(fig)

fig, axes = plt.subplots(2, 2, figsize=(12, 6), layout="constrained", sharex=True)
for ax, (day, title) in zip(axes.flat, [
    ("2022-04-21", "Score rebounded while price fell"),
    ("2024-03-04", "Score jumped near the end of an advance"),
    ("2025-09-09", "Score reversed during a brief rally"),
    ("2025-05-20", "Price behavior changed with a small score move"),
]):
    center = pd.Timestamp(day, tz="UTC")
    case = daily.loc[center - pd.Timedelta(days=10):center + pd.Timedelta(days=14)]
    x = (case.index - center).days
    ax.plot(x, case.close_btc / case.close_btc.loc[center] * 100,
            color="#087e7b", label="BTC close, day 0 = 100")
    second = ax.twinx()
    second.plot(x, case.score, color="#7653a6", alpha=.9, label="Index")
    second.set_ylim(-.05, 1.05)
    ax.axvline(0, ls="--", color="#64748b", lw=.8)
    ax.set_title(f"{day} | {title}", fontsize=10)
    ax.set_xlabel("Days from marked close")
    ax.set_ylabel("BTC close, indexed")
    second.set_ylabel("Index")
fig.suptitle("Transmission swings and BTC paths")
fig.savefig(FIGURES / "btc_swing_examples.png", dpi=160)
plt.close(fig)
print(f"BTC rows: {len(btc)}; ambiguous dates excluded: {len(ambiguous_days)}")
print(f"Missing UTC dates: {len(calendar.difference(btc.index)) - len(ambiguous_days)}")
print(f"Alert days: {int(alert.sum())}; alert episodes: {len(events)}")
print(annual.to_string())
