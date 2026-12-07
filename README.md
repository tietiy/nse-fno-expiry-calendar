# NSE F&O expiry calendar: every expiry since 2016, plus upcoming dates

Every NSE futures and options expiry date from January 2016 to December 2026 (Nifty, Bank Nifty, Fin Nifty, Midcap Nifty, Nifty Next 50, other index contracts and stock F&O), plus the upcoming expiries to the end of 2027, as CSV and a subscribable `.ics` calendar.

**Last updated:** 8 December 2026 · **Compiled by Abhishek Lalwani, [tietiy.in](https://tietiy.in/)** · Human-readable page: [tietiy.in/fno-expiry-dates](https://tietiy.in/fno-expiry-dates/)

## What is here

| File | Rows | What it holds |
|---|---|---|
| [`data/expiry_history.csv`](data/expiry_history.csv) | 1,864 | Actual expiry dates, 15-Jan-2016 to 1-Dec-2026, one row per underlying per expiry. |
| [`data/expiry_upcoming.csv`](data/expiry_upcoming.csv) | 124 | Expiries from 8-Dec-2026 to 28-Dec-2027. `status = listed` (32 rows): NSE has already listed contracts with that date. `status = computed` (92 rows): worked out from NSE's current rule, **not yet listed by NSE**. |
| [`nse_fno_expiry.ics`](nse_fno_expiry.ics) | 122 events | NIFTY weekly and monthly expiry days from Sep 2025 (start of Tuesday expiries) to Dec 2027. Computed dates say "(computed)" in the title. |

History by underlying: BANKNIFTY 472, NIFTY 445, FINNIFTY 227, MIDCPNIFTY 173, stock F&O 131 (one per month), NIFTYIT 104, NIFTYCPSE 95, NIFTYMID50 36, NIFTYINFRA 34, NIFTYPSE 34, FTSE100 34, NIFTYNXT50 31, DJIA 22, S&P500 22, NIFTYFPI 4.

### Columns: `expiry_history.csv`

| Column | Meaning |
|---|---|
| `expiry_date` | ISO date of the expiry |
| `weekday` | Day name (expiries moved from Thursday to Tuesday from September 2025; holiday weeks move them earlier) |
| `underlying` | Index symbol as NSE writes it (`NIFTY`, `BANKNIFTY`, ...) or `STOCKS` for all single-stock F&O |
| `segment` | `index` or `stock` |
| `expiry_type` | `monthly` if futures expired that day (the monthly cycle), `weekly` if only options did |
| `futures`, `options` | Whether futures / options contracts expired that day |
| `stock_underlyings` | For `STOCKS`: how many stocks had contracts expiring that day |
| `last_trading_date` | Last session for those contracts. Equal to `expiry_date` except one case (below) |
| `evidence` | How the date was confirmed |
| `note` | Special cases |

### Columns: `expiry_upcoming.csv`

`expiry_date, weekday, underlying, segment, expiry_type, status, basis`. `status` is `listed` or `computed`; `basis` explains which.

## How the dates were derived

**Past expiries (facts).** From NSE's daily F&O bhavcopy, which lists every contract with its expiry date. An expiry date counts for an underlying when contracts with that expiry traded in the bhavcopy of that same day. Dates that NSE scheduled but later moved (holiday changes, the 2025 switch to Tuesday) never pass this test, so the file holds only expiries that actually happened. One exception is noted in the file: the MIDCPNIFTY weekly contract dated 22-Jan-2024 was settled at the Saturday special session on 20-Jan-2024, after 22 January became a holiday (NSE circular NSE/MSD/60340).

This repository does **not** include the bhavcopy files themselves. `scripts/extract_expiries.py` rebuilds the history from bhavcopy files you download from NSE.

**Upcoming expiries.**
1. `listed`: the date of contracts already open on NSE in the F&O bhavcopy of 7-Dec-2026. These include NSE's own holiday moves: the January 2027 monthly expiry is **Monday 25-Jan-2027**, because Tuesday 26 January is Republic Day.
2. `computed`: NSE's current rule from circular [NSE/FAOP/68747](https://nsearchives.nseindia.in/content/circulars/FAOP68747.pdf) (25-Jun-2025): NIFTY weekly options expire on Tuesday; monthly contracts of NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, NIFTYNXT50 and all stocks expire on the last Tuesday of the month; a holiday moves the expiry to the previous trading day. **NSE has not published its 2027 holiday list yet**, so any computed 2027 date may still move. `scripts/compute_upcoming.py` takes a holiday CSV (for example from [tietiy/nse-market-holidays](https://github.com/tietiy/nse-market-holidays)) so the dates can be recomputed once the list is out.

**Check:** run on Sep 2025 to Dec 2026 with NSE's holidays, the rule gives exactly the 141 actual NIFTY weekly and monthly expiries in the history file, including the holiday moves to Monday 30-Mar-2026 and Monday 23-Nov-2026.

## Quick use

```python
import pandas as pd
base = "https://raw.githubusercontent.com/tietiy/nse-fno-expiry-calendar/main/data/"
hist = pd.read_csv(base + "expiry_history.csv", parse_dates=["expiry_date"])
nifty_monthly = hist[(hist.underlying == "NIFTY") & (hist.expiry_type == "monthly")]
upcoming = pd.read_csv(base + "expiry_upcoming.csv", parse_dates=["expiry_date"])
```

Calendar feed URL: `https://raw.githubusercontent.com/tietiy/nse-fno-expiry-calendar/main/nse_fno_expiry.ics`

## Licence and attribution

The compilation is released under **[CC BY 4.0](LICENSE)**. It contains expiry dates only, derived from fields in NSE's published files; it contains no prices, volumes, open interest or bhavcopy rows. Credit line:

> Source: NSE; compiled by tietiy.in (Abhishek Lalwani) — https://github.com/tietiy/nse-fno-expiry-calendar

Not affiliated with or endorsed by NSE. Provided as is, with no warranty; NSE's contract list and circulars are the final word on any date. Descriptive data, not investment advice. Corrections: open an issue, or write to contact@tietiy.in.

## Citation

```bibtex
@misc{lalwani_nse_fno_expiry_calendar_2026,
  author       = {Lalwani, Abhishek},
  title        = {NSE F\&O expiry calendar (2016--2027)},
  year         = {2026},
  publisher    = {GitHub},
  howpublished = {\url{https://github.com/tietiy/nse-fno-expiry-calendar}},
  note         = {Derived from NSE F\&O bhavcopy expiry fields and NSE circulars by tietiy.in. Licence: CC BY 4.0}
}
```

## Related open datasets

More free Indian market datasets: [tietiy/india-market-open-data](https://github.com/tietiy/india-market-open-data). Free CSV downloads on the site: [tietiy.in/data](https://tietiy.in/data/).
