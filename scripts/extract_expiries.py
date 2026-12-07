#!/usr/bin/env python3
"""Rebuild data/expiry_history.csv from NSE F&O bhavcopy zip files you download yourself.

NSE publishes the daily F&O bhavcopy at
  old format (to 2024-07-05):  https://nsearchives.nseindia.com/content/historical/DERIVATIVES/<YYYY>/<MON>/fo<DDMONYYYY>bhav.csv.zip
  UDiFF format (from 2024-07-08): https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_<YYYYMMDD>_F_0000.csv.zip
This repository does NOT redistribute those files. Save them as <YYYY-MM-DD>.csv.zip in one folder, then:

  python3 scripts/extract_expiries.py /path/to/folder > expiry_history.csv

Rule: an expiry date E counts for an underlying when contracts with expiry E traded in the bhavcopy
of day E (or, if there is no session on E, were listed in the last session before E). A date that was
scheduled but later revised away never meets this test, so the output holds actual expiries only.
stdlib only.
"""
import bisect
import collections
import csv
import datetime as dt
import io
import os
import sys
import zipfile

KIND = {"FUTIDX": ("IDX", "FUT"), "OPTIDX": ("IDX", "OPT"), "FUTSTK": ("STK", "FUT"), "OPTSTK": ("STK", "OPT"),
        "IDF": ("IDX", "FUT"), "IDO": ("IDX", "OPT"), "STF": ("STK", "FUT"), "STO": ("STK", "OPT")}


def pdate(x):
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%d-%b-%y"):
        try:
            return dt.datetime.strptime(x.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(x)


def read_day(path):
    z = zipfile.ZipFile(path)
    rd = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8", errors="replace"))
    h = [c.strip() for c in next(rd)]
    if "INSTRUMENT" in h:
        ii, si, ei = h.index("INSTRUMENT"), h.index("SYMBOL"), h.index("EXPIRY_DT")
    else:
        ii, si, ei = h.index("FinInstrmTp"), h.index("TckrSymb"), h.index("XpryDt")
    day = collections.defaultdict(lambda: collections.defaultdict(set))  # underlying -> expiry -> {FUT,OPT}
    stocks = collections.defaultdict(set)  # expiry -> stock symbols
    for row in rd:
        if len(row) <= ei or row[ii].strip() not in KIND:
            continue
        seg, kind = KIND[row[ii].strip()]
        e = pdate(row[ei])
        u = row[si].strip() if seg == "IDX" else "STOCKS"
        day[u][e].add(kind)
        if seg == "STK":
            stocks[e].add(row[si].strip())
    return day, stocks


def main(folder):
    files = {f[:10]: os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".csv.zip")}
    days = sorted(files)
    data = {d: read_day(files[d]) for d in days}
    kinds = collections.defaultdict(set)
    for d in days:
        for u, es in data[d][0].items():
            for e, k in es.items():
                kinds[(u, e)] |= k
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["expiry_date", "weekday", "underlying", "segment", "expiry_type", "futures", "options",
                "stock_underlyings", "last_trading_date"])
    out = []
    for (u, e), k in kinds.items():
        if e > days[-1]:
            continue
        if e in data and e in data[e][0].get(u, {}):
            ref = e
        else:
            i = bisect.bisect_left(days, e)
            ref = days[i - 1] if i > 0 else None
            if not ref or e not in data[ref][0].get(u, {}):
                continue  # scheduled but revised away
        n = len(data[ref][1].get(e, ())) if u == "STOCKS" else ""
        out.append([e, dt.date.fromisoformat(e).strftime("%A"), u, "stock" if u == "STOCKS" else "index",
                    "monthly" if "FUT" in k else "weekly", "yes" if "FUT" in k else "no",
                    "yes" if "OPT" in k else "no", n, ref])
    for r in sorted(out):
        w.writerow(r)


if __name__ == "__main__":
    main(sys.argv[1])
