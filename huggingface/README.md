---
license: cc-by-4.0
language:
- en
pretty_name: NSE F&O expiry calendar (2016-2027)
tags:
- finance
- india
- nse
- derivatives
- options
- futures
- calendar
size_categories:
- 1K<n<10K
configs:
- config_name: history
  data_files: data/expiry_history.csv
- config_name: upcoming
  data_files: data/expiry_upcoming.csv
---

# NSE F&O expiry calendar (2016-2027)

Every NSE futures and options expiry from January 2016 to December 2026 (1,864 rows: NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, NIFTYNXT50, other index contracts and stock F&O), plus 124 upcoming expiries to December 2027.

- **Past dates:** derived from the expiry field of NSE's daily F&O bhavcopy; an expiry counts only if its contracts traded on that day.
- **Upcoming dates:** `listed` = contracts NSE has already listed; `computed` = NSE's current rule (circular NSE/FAOP/68747), not yet listed. NSE's 2027 holiday list is not out, so computed 2027 dates may move.
- **No prices or bhavcopy rows** are included; dates only.
- **Compiled by:** Abhishek Lalwani, [tietiy.in](https://tietiy.in/). Mirror of [github.com/tietiy/nse-fno-expiry-calendar](https://github.com/tietiy/nse-fno-expiry-calendar).
- **Licence:** CC BY 4.0. Credit: "Source: NSE; compiled by tietiy.in". Not affiliated with NSE. Not investment advice.
