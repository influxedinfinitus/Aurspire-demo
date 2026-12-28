"""Draw BTC before and after the largest score change of each half-year.

Run: python before_after.py
Requires: pandas, matplotlib. Reads only data/results/btc_daily_derived.csv.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DAYS = 14
table = pd.read_csv(ROOT / "data/results/btc_daily_derived.csv", parse_dates=["date_utc"], index_col="date_utc")
daily = table.reindex(pd.date_range(table.index.min(), table.index.max(), freq="D", tz="UTC"))
# Each picture needs a price for every day.
complete = daily.close_btc.rolling(2 * DAYS + 1, center=True).count().eq(2 * DAYS + 1)
change = daily.abs_score_change_1d.where(complete)["2021":].dropna()
# A fixed rule selects the dates, so that they are not only the best-looking ones.
marked = change.groupby([change.index.year, (change.index.month > 6)]).idxmax()

plt.rcParams.update({"figure.facecolor": "#f8fafc", "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})
fig, axes = plt.subplots(4, 3, figsize=(12, 11), sharex=True, sharey=True, layout="constrained")
for ax, day in zip(axes.flat, marked, strict=True):
    path = daily.close_btc[day - pd.Timedelta(days=DAYS):day + pd.Timedelta(days=DAYS)]
    move = 100 * (path / path[day] - 1)
    x = (path.index - day).days
    ax.axhline(0, color="#cbd5e1", lw=.8)
    ax.axvline(0, color="#64748b", lw=.8, ls="--")
    ax.plot(x[x <= 0], move[x <= 0], color="#94a3b8", lw=2)
    ax.plot(x[x >= 0], move[x >= 0], color="#087e7b", lw=2.4)
    ax.scatter([0], [0], color="#c45c34", s=36, zorder=3)
    score = daily.score
    ax.set_title(f"{day:%b} {day.day}, {day.year}   score {score[day - pd.Timedelta(days=1)]:.2f} → {score[day]:.2f}", fontsize=10, loc="left")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
for ax in axes[-1]:
    ax.set_xticks([-14, -7, 0, 7, 14])
    ax.set_xlabel("Days from the score change")
axes[0, 0].text(-13.5, .04, "before", color="#64748b", transform=axes[0, 0].get_xaxis_transform())
axes[0, 0].text(13.5, .04, "after", color="#087e7b", ha="right", transform=axes[0, 0].get_xaxis_transform())
fig.suptitle("BTC before and after 12 large score changes", fontsize=14)
fig.savefig(ROOT / "figures/btc_before_after.png", dpi=160)

size = 100 * daily.close_btc.pct_change(fill_method=None).abs()
alert = daily.large_daily_swing.eq(True)
known = daily.large_daily_swing.notna()
print(f"Mean BTC move: {size[alert].mean():.1f}% on alert days, {size[known & ~alert].mean():.1f}% on other days")
for day in marked:
    p = daily.close_btc
    print(day.date(), *(f"{100 * (p[day + pd.Timedelta(days=b)] / p[day + pd.Timedelta(days=a)] - 1):+.0f}%" for a, b in ((-14, 0), (0, 14))))
