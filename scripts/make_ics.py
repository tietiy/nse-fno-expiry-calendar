#!/usr/bin/env python3
"""Build nse_fno_expiry.ics (stdlib only) from data/expiry_history.csv and data/expiry_upcoming.csv.

One all-day event per date: "NSE F&O monthly expiry" (index + stock monthly contracts) or
"NIFTY weekly expiry". Covers 2025-09-01 (start of Tuesday expiries) onward. Computed dates say so.
"""
import collections
import csv
import datetime as dt
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
MAIN = ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "NIFTYNXT50", "STOCKS"]


def esc(s):
    return s.replace("\\", "\\\\").replace(";", r"\;").replace(",", r"\,").replace("\n", r"\n")


def fold(line):
    out, cur = [], line.encode("utf-8")
    while len(cur) > 75:
        cut = 75
        while (cur[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(cur[:cut].decode())
        cur = b" " + cur[cut:]
    out.append(cur.decode())
    return "\r\n".join(out)


events = collections.defaultdict(lambda: {"u": set(), "computed": False, "monthly": False})
with open(ROOT / "data" / "expiry_history.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["expiry_date"] >= "2025-09-01" and r["underlying"] in MAIN:
            e = events[r["expiry_date"]]
            e["u"].add(r["underlying"])
            e["monthly"] |= r["expiry_type"] == "monthly"
with open(ROOT / "data" / "expiry_upcoming.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["underlying"] in MAIN:
            e = events[r["expiry_date"]]
            e["u"].add(r["underlying"])
            e["monthly"] |= r["expiry_type"] == "monthly"
            e["computed"] |= r["status"] == "computed"

lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tietiy.in//NSE F&O expiry open data//EN",
         "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:NSE F&O expiry dates (tietiy open data)",
         "X-WR-TIMEZONE:Asia/Kolkata",
         "X-WR-CALDESC:NIFTY weekly and NSE monthly F&O expiry dates. Past dates from NSE F&O bhavcopy expiry "
         "fields; future dates listed by NSE or computed from the current rule (marked). Compiled by Abhishek "
         "Lalwani\\, tietiy.in. Not affiliated with NSE."]
for d in sorted(events):
    e = events[d]
    day = dt.date.fromisoformat(d)
    names = [u if u != "STOCKS" else "stock F&O" for u in MAIN if u in e["u"]]
    title = "NSE F&O monthly expiry" if e["monthly"] else "NIFTY weekly expiry"
    if e["computed"]:
        title += " (computed)"
    desc = "Contracts expiring: " + ", ".join(names) + "."
    if e["computed"]:
        desc += (" Computed from NSE's rule (NSE/FAOP/68747): Tuesday weekly, last Tuesday monthly, previous "
                 "trading day if a holiday. Check NSE's contract list before relying on it.")
    lines += ["BEGIN:VEVENT", f"UID:nse-expiry-{d}.open-data.tietiy.in", f"DTSTAMP:{STAMP}",
              f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + dt.timedelta(days=1):%Y%m%d}",
              f"SUMMARY:{esc(title)}", f"DESCRIPTION:{esc(desc)}", "TRANSP:TRANSPARENT", "END:VEVENT"]
lines.append("END:VCALENDAR")
(ROOT / "nse_fno_expiry.ics").write_text("\r\n".join(fold(x) for x in lines) + "\r\n", encoding="utf-8")
print(f"wrote nse_fno_expiry.ics with {len(events)} events")
