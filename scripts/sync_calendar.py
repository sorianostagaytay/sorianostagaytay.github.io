"""Update booked.json from the resort's Google Calendar.

Reads the calendar's secret iCal address from the GCAL_ICS_URL environment
variable and writes only the booked nights (dates) to booked.json. Event
titles, guest names and notes are never written or printed.

A booked date means one night: check-in 3:00 PM that day, check-out 12:00 NN
the next day.
  - Timed event (e.g. Dec 4 3:00 PM to Dec 5 12:00 NN): every night from the
    start date up to the day before the end date. Same-day events count as
    that day's night.
  - All-day event: every day the event covers in the calendar.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events

TZ = ZoneInfo("Asia/Manila")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "booked.json")
KEEP_PAST_DAYS = 31
AHEAD_DAYS = 400


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "sorianos-calendar-sync"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def to_local(v):
    if isinstance(v, dt.datetime):
        if v.tzinfo is None:
            v = v.replace(tzinfo=TZ)
        return v.astimezone(TZ)
    return v


def nights_for(ev):
    if str(ev.get("STATUS", "")).upper() == "CANCELLED":
        return []
    if str(ev.get("TRANSP", "")).upper() == "TRANSPARENT":
        return []  # marked "Free" in Google Calendar
    start = to_local(ev.decoded("DTSTART"))
    end = to_local(ev.decoded("DTEND")) if ev.get("DTEND") else None
    if isinstance(start, dt.datetime):
        s = start.date()
        e = end.date() if end else s
        if e <= s:
            return [s]
        return [s + dt.timedelta(days=i) for i in range((e - s).days)]
    s = start
    e = end if end else s + dt.timedelta(days=1)
    if e <= s:
        e = s + dt.timedelta(days=1)
    return [s + dt.timedelta(days=i) for i in range((e - s).days)]


def main():
    url = os.environ.get("GCAL_ICS_URL", "").strip()
    if not url:
        print("GCAL_ICS_URL is not set: booked.json left unchanged.")
        return 0
    raw = fetch(url)
    if b"BEGIN:VCALENDAR" not in raw[:2000]:
        print("The calendar address did not return a calendar: booked.json left unchanged.")
        return 1
    cal = icalendar.Calendar.from_ical(raw)

    today = dt.datetime.now(TZ).date()
    lo = today - dt.timedelta(days=KEEP_PAST_DAYS)
    hi = today + dt.timedelta(days=AHEAD_DAYS)
    booked = set()
    for ev in recurring_ical_events.of(cal).between(lo - dt.timedelta(days=30), hi):
        for d in nights_for(ev):
            if lo <= d <= hi:
                booked.add(d.isoformat())

    new = sorted(booked)
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    state = {"booked": new, "updated": today.isoformat()}
    if old.get("booked") == new and old.get("updated") == state["updated"]:
        print(f"No change ({len(new)} booked nights).")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, separators=(",", ":"))
        f.write("\n")
    print(f"booked.json updated: {len(new)} booked nights.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
