#!/usr/bin/env python3
"""Daily dust, haze and visibility counts from the reports of Dubai International Airport.

Source: NOAA Global Historical Climatology Network hourly (GHCNh), station AEI0000OMDB, no key, no account. It replaced
the Integrated Surface Database, whose open files stopped in August 2025. The raw files stay in a local cache; what is
written to the repository is a derived daily table.

    python scripts/fetch_station.py --cache cache/station --out source          # all years, about 280 MB
    python scripts/fetch_station.py --cache cache/station --out source --recent # this year and last

A day is the local day (UTC+4). An "hour" is a clock hour with at least one report, so years with half-hourly reports do
not count double. Two kinds of report matter: METAR for aviation, every half hour, and SYNOP for the weather services,
every three hours. Since 2013 light dust stands almost only in the SYNOP ones, so their hours are counted too.
"""
import argparse
import csv
import datetime as dt
import io
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from topup import merge_days

STATION = "AEI0000OMDB"
URL = ("https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/{year}/psv/"
       "GHCNh_" + STATION + "_{year}.psv")
FIRST_YEAR = 1983
LOCAL = dt.timedelta(hours=4)
# WMO present-weather table 4677
DUST = {"06", "07", "08", "09", "30", "31", "32", "33", "34", "35"}
HAZE = {"05"}
WET = {"10", "11", "12"} | {str(c) for c in range(40, 100)}   # mist, fog, rain, showers, thunderstorms
SYNOPTIC = {"FM12", "SYMT"}          # SYNOP, and SYNOP merged with METAR
GOOD = {"", "0", "1", "4", "5", "9"}  # quality flags of the archive that mean "not rejected"
TREND = re.compile(r"\b(?:TEMPO|BECMG|NOSIG|RMK)\b")
WEATHER = re.compile(r"^(?:[-+]|VC)?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?"
                     r"(?:DZ|RA|SN|SG|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PO|SQ|FC|SS|DS)*$")
FIELDS = ["date", "hours", "synoptic_hours", "vis_hours", "min_vis_m", "median_vis_m", "hours_vis_le_5km",
          "hours_vis_le_1km", "dust_hours", "haze_hours", "wet_hours", "dust_hours_vis_le_5km", "dust_hours_vis_le_1km"]


def download(year, cache, force):
    path = os.path.join(cache, f"ghcnh_{year}.psv")
    if os.path.exists(path) and not force:
        return path
    for k in range(4):
        try:
            req = urllib.request.Request(URL.format(year=year), headers={"User-Agent": "dubai-air build"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if not data.startswith(b"STATION|"):
                raise ValueError("not a GHCNh file")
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


def metar(remark):
    """(visibility in metres or None, weather groups) that a METAR text observed; (None, None) for any other text.

    The trend at the end of a METAR ("BECMG 4000 BLDU") is a two-hour forecast, not an observation, and is cut off.
    """
    m = re.search(r"\b\d{6}Z\b", remark)
    if not m:
        return None, None
    words = TREND.split(remark[m.end():])[0].replace("=", " ").split()
    vis = None
    for w in words:
        if w == "CAVOK":
            vis = 9999
        elif re.fullmatch(r"\d{4}(?:NDV)?", w):
            vis = int(w[:4])
        else:
            continue
        break
    return vis, [w for w in words if w[-2:].isalpha() and WEATHER.match(w)]


def daily(lines):
    """The lines of one raw year file -> {local date: {clock hour: facts}}."""
    days = {}
    reader = csv.DictReader(lines, delimiter="|", quoting=csv.QUOTE_NONE)
    kinds = [c for c in reader.fieldnames if c.endswith("_Report_Type")]
    for r in reader:
        try:
            t = dt.datetime.fromisoformat(r["DATE"]) + LOCAL
        except ValueError:
            continue
        h = days.setdefault(t.date(), {}).setdefault(t.hour, {"vis": None, "codes": set(), "synoptic": False})
        if any(r[c] in SYNOPTIC for c in kinds):
            h["synoptic"] = True
        seen, groups = metar(r.get("REM") or "")
        vis = None
        if r["visibility"]:
            if r["visibility_Quality_Code"] in GOOD:
                vis = round(float(r["visibility"]) * 1000)
        else:                                    # since April 2026 only the text of the METAR has it
            vis = seen
        if vis is not None:
            h["vis"] = vis if h["vis"] is None else min(h["vis"], vis)
        for i in "123":
            code = r[f"pres_wx_MW{i}"].split(":")[-1]      # "DU:06" -> "06"
            if not code:
                continue
            if groups is not None and not groups and r[f"pres_wx_MW{i}_Report_Type"] not in SYNOPTIC:
                continue                         # the archive read the weather from the forecast trend
            h["codes"].add(code)
    return days


def summarise(date, hours):
    vis = sorted(h["vis"] for h in hours.values() if h["vis"] is not None)
    dust = [h for h in hours.values() if h["codes"] & DUST]
    return {
        "date": date.isoformat(), "hours": len(hours), "synoptic_hours": sum(h["synoptic"] for h in hours.values()),
        "vis_hours": len(vis),
        "min_vis_m": vis[0] if vis else "", "median_vis_m": vis[len(vis) // 2] if vis else "",
        "hours_vis_le_5km": sum(v <= 5000 for v in vis), "hours_vis_le_1km": sum(v <= 1000 for v in vis),
        "dust_hours": len(dust),
        "haze_hours": sum(bool(h["codes"] & HAZE) and not h["codes"] & DUST for h in hours.values()),
        "wet_hours": sum(bool(h["codes"] & WET) for h in hours.values()),
        "dust_hours_vis_le_5km": sum(h["vis"] is not None and h["vis"] <= 5000 for h in dust),
        "dust_hours_vis_le_1km": sum(h["vis"] is not None and h["vis"] <= 1000 for h in dust),
    }


def read_year(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        return daily(f)


def join_hours(days, more):
    """Add the hours of one year file to those of another; the local new year's day is split between two files."""
    for d, hours in more.items():
        days.setdefault(d, {}).update(hours)


def main(argv=None, today=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache/station")
    ap.add_argument("--out", default="source")
    ap.add_argument("--recent", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.cache, exist_ok=True)
    today = today or (dt.datetime.now(dt.timezone.utc) + LOCAL).date()
    out = os.path.join(a.out, "airport_daily.csv")
    old = {}
    if a.recent and os.path.exists(out):
        with open(out, newline="") as f:
            old = {r["date"]: r for r in csv.DictReader(f)}
    years = range(today.year - 1, today.year + 1) if old else range(FIRST_YEAR, today.year + 1)
    with ThreadPoolExecutor(6) as ex:
        paths = list(ex.map(lambda y: download(y, a.cache, force=y >= today.year - 1), years))
    days = {}
    for y, p in zip(years, paths):
        if p is None:
            print("no file for", y, file=sys.stderr)
            continue
        join_hours(days, read_year(p))
    new = {d.isoformat(): {k: str(v) for k, v in summarise(d, h).items()}
           for d, h in days.items() if d < today and d.year >= FIRST_YEAR}
    rows = merge_days(old, new, counts=("hours", "synoptic_hours"))
    buf = io.StringIO()
    w = csv.DictWriter(buf, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))
    if os.path.exists(out) and open(out).read() == buf.getvalue():
        print("no change", file=sys.stderr)
        return
    with open(out, "w") as f:
        f.write(buf.getvalue())
    print("wrote", out, len(rows), "days", min(rows), max(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
