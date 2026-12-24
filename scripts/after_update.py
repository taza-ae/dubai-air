#!/usr/bin/env python3
"""Run after the monthly update, before the commit. Plain Python, no packages.

1. Compares the daily tables with the last commit. A finished day may gain reports, never lose them, and no day may
   disappear. If one does, the run stops and nothing is committed.
2. Writes checks/last_checked.csv: when each source was last looked at, and how far it reached on that day.

    python scripts/after_update.py [--today 2027-01-06] [--silent station,cams]

Sources named in --silent did not answer: they keep the date of the last real look.
"""
import argparse
import csv
import datetime as dt
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = {                       # table: the columns that count reports
    "source/airport_daily.csv": ("hours", "synoptic_hours"),
    "source/monitor_daily.csv": ("hours",),
    "source/power_aod_daily.csv": (),
    "data/forecast_daily.csv": (),
}
SOURCES = {"power": ("NASA POWER, CERES SYN1deg", "source/power_aod_daily.csv"),
           "cams": ("CAMS forecasts through Open-Meteo", "data/forecast_daily.csv"),
           "monitor": ("PM2.5 monitor through OpenAQ", "source/monitor_daily.csv"),
           "station": ("NOAA GHCNh, Dubai International", "source/airport_daily.csv")}
LOG = "checks/last_checked.csv"


def log_lines(today, silent, before, newest):
    """`before` is the last log as {source: looked_on}; `newest` gives the last day in a table."""
    lines = ["source,looked_on,newest_day"]
    for key, (name, path) in SOURCES.items():
        looked = before.get(name, "") if key in silent else today
        lines.append(f'"{name}",{looked},{newest(path)}')
    return lines


def losses(before, after, counts):
    """Days of `before` that are missing from `after` or rest on fewer reports there. Both are {date: row}."""
    bad = []
    for day, row in before.items():
        if day not in after:
            bad.append(f"{day} disappeared")
        else:
            bad += [f"{day} {c} {row[c]} -> {after[day][c]}" for c in counts
                    if c in row and int(after[day][c] or 0) < int(row[c] or 0)]
    return bad


def read(text):
    return {r["date"]: r for r in csv.DictReader(io.StringIO(text))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default=dt.datetime.now(dt.timezone.utc).date().isoformat())
    ap.add_argument("--silent", default="", help="comma-separated: " + ", ".join(SOURCES))
    a = ap.parse_args()
    os.chdir(ROOT)
    bad = []
    for path, counts in TABLES.items():
        old = subprocess.run(["git", "show", "HEAD:" + path], capture_output=True, text=True, check=True).stdout
        with open(path, encoding="utf-8") as f:
            bad += [f"{path}: {x}" for x in losses(read(old), read(f.read()), counts)]
    if bad:
        print("\n".join(bad[:40]), file=sys.stderr)
        raise SystemExit(f"{len(bad)} finished days lost reports; nothing should be committed")
    before = {}
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            before = {r["source"]: r["looked_on"] for r in csv.DictReader(f)}

    def newest(path):
        with open(path, encoding="utf-8") as f:
            return max(read(f.read()))
    lines = log_lines(a.today, {x for x in a.silent.split(",") if x}, before, newest)
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
