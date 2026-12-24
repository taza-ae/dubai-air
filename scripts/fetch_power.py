#!/usr/bin/env python3
"""Daily aerosol optical depth over Dubai from NASA POWER (source product: CERES SYN1deg).

One request to the open POWER API, no key: https://power.larc.nasa.gov/ . The value is for the
1 x 1 degree CERES cell that holds the point; days are local solar days.

    python scripts/fetch_power.py --out source
"""
import argparse
import datetime as dt
import os
import sys
import time
import urllib.request

LAT, LON = 25.2, 55.3
FIRST = "20010101"
API = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=AOD_55&community=AG"
       "&longitude={lon}&latitude={lat}&start={start}&end={end}&format=CSV")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="source")
    a = ap.parse_args()
    end = (dt.date.today() - dt.timedelta(days=2)).strftime("%Y%m%d")
    url = API.format(lon=LON, lat=LAT, start=FIRST, end=end)
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                text = r.read().decode()
            break
        except Exception as e:
            print("retry:", e, file=sys.stderr)
            time.sleep(10 * (k + 1))
    else:
        raise SystemExit("POWER did not answer")
    body = text.split("-END HEADER-")[1].strip().splitlines()
    if body[0].strip() != "YEAR,DOY,AOD_55":
        raise SystemExit("unexpected header: " + body[0])
    rows = ["date,aod_55"]
    for line in body[1:]:
        y, doy, v = line.split(",")
        if float(v) < 0:          # -999 = not yet published
            continue
        d = dt.date(int(y), 1, 1) + dt.timedelta(days=int(doy) - 1)
        rows.append(f"{d.isoformat()},{float(v):.2f}")
    out = os.path.join(a.out, "power_aod_daily.csv")
    new = "\n".join(rows) + "\n"
    if os.path.exists(out) and len(rows) < len(open(out).read().splitlines()):
        raise SystemExit(f"POWER sent {len(rows) - 1} days, fewer than are already here: table left as it was")
    if os.path.exists(out) and open(out).read() == new:
        print("no change", file=sys.stderr)
        return
    with open(out, "w") as f:
        f.write(new)
    print("wrote", out, len(rows) - 1, "days", rows[1][:10], rows[-1][:10], file=sys.stderr)


if __name__ == "__main__":
    main()
