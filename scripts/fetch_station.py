#!/usr/bin/env python3
"""Daily dust, haze and visibility counts from the hourly reports of Dubai International Airport.

Source: NOAA Integrated Surface Database, global-hourly files, station 41194099999 (no key, no account).
The raw hourly files stay in a local cache; what is written to the repository is a derived daily table.

    python scripts/fetch_station.py --cache cache/station --out source          # all years
    python scripts/fetch_station.py --cache cache/station --out source --recent # this year and last

A day is the local day (UTC+4). An "hour" is a clock hour with at least one report, so years with
half-hourly reports do not count double.
"""
import argparse
import csv
import datetime as dt
import os
import sys
import time
import urllib.error
import urllib.request

STATION = "41194099999"
URL = "https://noaa-global-hourly-pds.s3.amazonaws.com/{year}/" + STATION + ".csv"   # NOAA open data bucket
FIRST_YEAR = 1983
LOCAL = dt.timedelta(hours=4)
# WMO present-weather table 4677
DUST = {"06", "07", "08", "09", "30", "31", "32", "33", "34", "35"}
HAZE = {"05"}
SMOKE = {"04"}
WET = {"10", "11", "12"} | {str(c) for c in range(40, 100)}   # mist, fog, rain, showers, thunderstorms
FIELDS = ["date", "hours", "vis_hours", "min_vis_m", "median_vis_m", "hours_vis_le_5km", "hours_vis_le_1km",
          "dust_hours", "haze_hours", "wet_hours", "dust_hours_vis_le_5km", "dust_hours_vis_le_1km"]


def download(year, cache, force):
    path = os.path.join(cache, f"isd_{year}.csv")
    if os.path.exists(path) and not force:
        return path
    for k in range(4):
        try:
            req = urllib.request.Request(URL.format(year=year), headers={"User-Agent": "dubai-air build"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if not data.startswith(b'"STATION"'):
                return None
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
            return path
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(5 * (k + 1))
        except Exception as e:
            print(f"retry {year}: {e}", file=sys.stderr)
            time.sleep(5 * (k + 1))
    raise SystemExit(f"could not download {year}")


def daily(path):
    """One raw year file -> {local date: {clock hour: facts}}."""
    days = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                t = dt.datetime.fromisoformat(r["DATE"]) + LOCAL
            except ValueError:
                continue
            h = days.setdefault(t.date(), {}).setdefault(t.hour, {"vis": None, "codes": set()})
            parts = (r.get("VIS") or "").split(",")
            if len(parts) >= 2 and parts[0].isdigit() and parts[0] != "999999" and parts[1] in "01459":
                v = int(parts[0])
                h["vis"] = v if h["vis"] is None else min(h["vis"], v)
            for col in ("MW1", "MW2", "MW3"):
                c = (r.get(col) or "").split(",")[0]
                if c:
                    h["codes"].add(c)
    return days


def summarise(date, hours):
    vis = sorted(h["vis"] for h in hours.values() if h["vis"] is not None)
    dust = [h for h in hours.values() if h["codes"] & DUST]
    row = {
        "date": date.isoformat(), "hours": len(hours), "vis_hours": len(vis),
        "min_vis_m": vis[0] if vis else "", "median_vis_m": vis[len(vis) // 2] if vis else "",
        "hours_vis_le_5km": sum(v <= 5000 for v in vis), "hours_vis_le_1km": sum(v <= 1000 for v in vis),
        "dust_hours": len(dust),
        "haze_hours": sum(bool(h["codes"] & HAZE) and not h["codes"] & DUST for h in hours.values()),
        "wet_hours": sum(bool(h["codes"] & WET) for h in hours.values()),
        "dust_hours_vis_le_5km": sum(h["vis"] is not None and h["vis"] <= 5000 for h in dust),
        "dust_hours_vis_le_1km": sum(h["vis"] is not None and h["vis"] <= 1000 for h in dust),
    }
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache/station")
    ap.add_argument("--out", default="source")
    ap.add_argument("--recent", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    this_year = dt.date.today().year
    out = os.path.join(a.out, "airport_daily.csv")
    rows = {}
    if a.recent and os.path.exists(out):
        with open(out, newline="") as f:
            rows = {r["date"]: r for r in csv.DictReader(f)}
    years = range(this_year - 1, this_year + 1) if a.recent and rows else range(FIRST_YEAR, this_year + 1)
    days = {}
    for y in years:
        p = download(y, a.cache, force=y >= this_year - 1 and a.recent)
        if p is None:
            print("no file for", y, file=sys.stderr)
            continue
        for d, hours in daily(p).items():
            days.setdefault(d, {}).update(hours)
    today = (dt.datetime.now(dt.timezone.utc) + LOCAL).date()
    for d, hours in days.items():
        if d < today and d.year >= FIRST_YEAR:
            rows[d.isoformat()] = {k: str(v) for k, v in summarise(d, hours).items()}
    text_rows = [rows[k] for k in sorted(rows)]
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(text_rows)
    if os.path.exists(out) and open(out).read() == buf.getvalue():
        print("no change", file=sys.stderr)
        return
    with open(out, "w") as f:
        f.write(buf.getvalue())
    print("wrote", out, len(text_rows), "days", text_rows[0]["date"], text_rows[-1]["date"], file=sys.stderr)


if __name__ == "__main__":
    main()
