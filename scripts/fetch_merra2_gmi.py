#!/usr/bin/env python3
"""Monthly aerosol fields of NASA's MERRA-2 GMI simulation for the four model cells around Dubai.

Source: NASA GMAO GrADS Data Server, collection tavgM_2d_aer_Nx (monthly means, 1980-2019),
https://opendap.nccs.nasa.gov/dods/merra2_gmi/ . No account is needed.

The server opens one file per month and variable, so requests are kept to one variable and one
year each. A finished year is cached; run again to resume.

    python scripts/fetch_merra2_gmi.py --cache cache/merra2_gmi --out source
"""
import argparse
import concurrent.futures as cf
import csv
import os
import sys
import time
import urllib.request

BASE = "https://opendap.nccs.nasa.gov/dods/merra2_gmi/tavgM_2d_aer_Nx.ascii?"
# The model grid is 0.5 degree in latitude and 0.625 degree in longitude.
LAT_IDX = (230, 231)   # 25.0 N, 25.5 N
LON_IDX = (376, 377)   # 55.0 E, 55.625 E
LATS = (25.0, 25.5)
LONS = (55.0, 55.625)
VARS = ["pm25", "pm", "dusmass", "dusmass25", "sssmass", "totexttau", "duexttau"]
FIRST_YEAR, LAST_YEAR = 1980, 2019
MISSING = 1.0e14


def url(var, year):
    a = (year - FIRST_YEAR) * 12
    return "%s%s[%d:%d][%d:%d][%d:%d]" % (BASE, var, a, a + 11, LAT_IDX[0], LAT_IDX[1], LON_IDX[0], LON_IDX[1])


def parse(text, var):
    """Return {(month_index, lat_index): [value at lon 0, value at lon 1]} from the server's text reply."""
    lines = text.splitlines()
    if not lines or not lines[0].startswith(var + ","):
        raise ValueError("unexpected reply: %r" % text[:120])
    out = {}
    for line in lines[1:]:
        if not line.strip():
            continue  # a blank line separates the months
        if not line.startswith("["):
            break  # the coordinate arrays follow the values
        head, rest = line.split(",", 1)
        t, j = [int(x) for x in head.strip("[]").split("][")]
        out[(t, j)] = [float(x) for x in rest.split(",")]
    if len(out) != 12 * 2:
        raise ValueError("incomplete reply for %s: %d rows" % (var, len(out)))
    return out


def get(var, year, tries=6):
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(url(var, year), timeout=170) as r:
                return parse(r.read().decode("ascii", "replace"), var)
        except Exception as e:  # the server times out under load; wait and try again
            last = e
            print("retry %s %d: %s" % (var, year, e), file=sys.stderr, flush=True)
            time.sleep(10 + 20 * k)
    raise RuntimeError("%s %d: %s" % (var, year, last))


def fetch_year(cache, year):
    path = os.path.join(cache, "merra2_gmi_%d.csv" % year)
    if os.path.exists(path):
        return path, False
    data = {v: get(v, year) for v in VARS}
    rows = []
    for m in range(12):
        for j, lat in enumerate(LATS):
            for i, lon in enumerate(LONS):
                row = [year, m + 1, lat, lon]
                for v in VARS:
                    x = data[v][(m, j)][i]
                    row.append("" if abs(x) > MISSING else repr(x))
                rows.append(row)
    tmp = path + ".part"
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "lat", "lon"] + VARS)
        w.writerows(rows)
    os.replace(tmp, path)
    return path, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", default="source", help="folder for the joined table")
    args = ap.parse_args()
    os.makedirs(args.cache, exist_ok=True)
    years = list(range(FIRST_YEAR, LAST_YEAR + 1))
    with cf.ThreadPoolExecutor(args.workers) as ex:
        for path, new in ex.map(lambda y: fetch_year(args.cache, y), years):
            print(("fetched " if new else "cached  ") + os.path.basename(path), flush=True)
    # one joined table for the build
    lines = []
    for y in years:
        with open(os.path.join(args.cache, f"merra2_gmi_{y}.csv")) as f:
            rows = f.read().splitlines()
        lines += rows if not lines else rows[1:]
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "merra2_gmi_monthly.csv"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
