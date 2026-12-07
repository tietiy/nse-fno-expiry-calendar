#!/usr/bin/env python3
"""Compute upcoming NSE F&O expiry dates from the current rule (stdlib only).

Rule (NSE circular NSE/FAOP/68747, 25-Jun-2025, effective for expiries from 1-Sep-2025):
  * NIFTY weekly options expire on Tuesday;
  * monthly contracts of NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, NIFTYNXT50 and all stock F&O
    expire on the last Tuesday of the month;
  * if that Tuesday is a trading holiday, expiry moves to the previous trading day.

Usage:
  python3 scripts/compute_upcoming.py 2026-12-08 2027-12-31 [holidays.csv]
holidays.csv: any CSV with a `date` column (for example nse_trading_holidays.csv from
https://github.com/tietiy/nse-market-holidays). Without it, only weekends are skipped.
Output is labelled `computed`: NSE's own contract listing always wins over this.
"""
import csv
import datetime as dt
import sys

MONTHLY = ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "NIFTYNXT50", "STOCKS"]


def main(start, end, hol_path=None):
    start, end = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    hol = set()
    if hol_path:
        hol = {r["date"] for r in csv.DictReader(open(hol_path, encoding="utf-8"))}

    def trading(d):
        return d.weekday() < 5 and d.isoformat() not in hol

    def roll_back(d):
        while not trading(d):
            d -= dt.timedelta(days=1)
        return d

    def last_tuesday(y, m):
        d = (dt.date(y, m, 28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        while d.weekday() != 1:
            d -= dt.timedelta(days=1)
        return d

    rows = []
    d = start
    while d.weekday() != 1:
        d += dt.timedelta(days=1)
    while d <= end:
        exp = roll_back(d)
        if d == last_tuesday(d.year, d.month):
            rows += [(exp, u, "monthly") for u in MONTHLY]
        else:
            rows.append((exp, "NIFTY", "weekly"))
        d += dt.timedelta(days=7)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["expiry_date", "weekday", "underlying", "expiry_type", "status"])
    for exp, u, t in rows:
        if exp >= start:
            w.writerow([exp.isoformat(), exp.strftime("%A"), u, t, "computed"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
