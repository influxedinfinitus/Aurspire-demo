# Data notes

`risk_signals_git.csv` has the columns `date`, `transmission index` and `close`, from 2019-12-30 through 2026-12-03. The files in `results/` come from it.

- **Dates:** `date` is the timestamp stored on the score row. Some rows label a close from the preceding day. Check this before you join another price feed.
- **Not a live record:** many rows were calculated later, and the export has no publication times. The pictures show history, not when a live signal was available.
- **Gaps:** 34 calendar dates are missing. Three more dates have conflicting records, and the script excludes them. It also excludes two rows that are not BTC.
- **Future prices:** columns with `next` in the name use later prices. Never treat them as known on that date.
- **Alert day:** the daily score change is above the 90th percentile of the 365 days before it.
