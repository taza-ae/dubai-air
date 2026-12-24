#!/usr/bin/env python3
"""Daily PM2.5 from the one open ground monitor in Dubai: the US Department of State monitor.

Read from the public OpenAQ archive (location 9339), which keeps the hourly values that the monitor
reported through AirNow. No key, no account. One small file per day.

    python scripts/fetch_monitor.py --cache cache/monitor --out source
    python scripts/fetch_monitor.py --cache cache/monitor --out source --recent   # this year and last

Writes source/monitor_daily.csv: date (local day), hours, pm25 (mean), pm25_peak_hour.
Hours below 0 or above 1000 micrograms per cubic metre are dropped as instrument faults.
"""
import argparse
import csv
import datetime as dt
import gzip
import io
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from topup import merge_days

LOCATION = 9339
BUCKET = "https://openaq-data-archive.s3.amazonaws.com/"
PREFIX = f"records/csv.gz/locationid={LOCATION}/"
VALID = (0.0, 1000.0)


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def list_keys(prefix):
    keys, token = [], ""
    while True:
        url = BUCKET + "?list-type=2&prefix=" + prefix + ("&continuation-token=" + urllib.request.quote(token, safe="") if token else "")
        text = get(url).decode()
        keys += re.findall(r"<Key>([^<]+)</Key>", text)
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", text)
        if not m:
            return keys
        token = m.group(1)


def one_day(key, cache):
    path = os.path.join(cache, os.path.basename(key))
    if not os.path.exists(path):
        data = get(BUCKET + key)
        with open(path, "wb") as f:
            f.write(data)
    hours = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["parameter"] != "pm25":
                continue
            v = float(r["value"])
            if VALID[0] <= v <= VALID[1]:
                hours[r["datetime"][:13]] = v          # local clock hour, as the archive writes it
    return hours


def main(argv=None, today=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache/monitor")
    ap.add_argument("--out", default="source")
    ap.add_argument("--recent", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.cache, exist_ok=True)
    out = os.path.join(a.out, "monitor_daily.csv")
    old = {}
    year = (today or dt.date.today()).year
    if a.recent and os.path.exists(out):
        with open(out, newline="") as f:
            old = {r["date"]: r for r in csv.DictReader(f)}
        keys = list_keys(PREFIX + f"year={year - 1}/") + list_keys(PREFIX + f"year={year}/")
    else:
        keys = list_keys(PREFIX)
    with ThreadPoolExecutor(16) as ex:
        parts = list(ex.map(lambda k: one_day(k, a.cache), keys))
    hours = {}
    for p in parts:
        hours.update(p)
    days = {}
    for h, v in hours.items():
        days.setdefault(h[:10], []).append(v)
    new = {d: {"date": d, "hours": str(len(v)), "pm25": f"{sum(v) / len(v):.1f}", "pm25_peak_hour": f"{max(v):.0f}"}
           for d, v in days.items()}
    rows = merge_days(old, new)
    buf = io.StringIO()
    w = csv.DictWriter(buf, ["date", "hours", "pm25", "pm25_peak_hour"], lineterminator="\n")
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
