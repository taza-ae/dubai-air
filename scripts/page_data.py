#!/usr/bin/env python3
"""Pack the tables for the page in docs/. Plain Python, no packages.

    python scripts/page_data.py       # data/ -> docs/data.js

Every day of optical depth becomes two characters: the value in hundredths, written in base 64.
"""
import csv
import datetime as dt
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
MISSING = 4095


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pack():
    with open(os.path.join(ROOT, "data", "meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    aod = {r["date"]: round(float(r["aod"]) * 100) for r in rows("data", "aod_daily.csv")}
    day, last, days = dt.date.fromisoformat(min(aod)), dt.date.fromisoformat(max(aod)), []
    first = day
    while day <= last:
        v = aod.get(day.isoformat(), MISSING)
        days.append(ALPHABET[v // 64] + ALPHABET[v % 64])
        day += dt.timedelta(1)
    return {
        "first": first.isoformat(), "days": "".join(days), "normal": meta["normal_periods"]["aod"],
        "change": [int(x) for x in meta["aod_input_change"].split("-")],
        "months": [{"hazy": float(r["aod_hazy_days"]), "dust": round(float(r["airport_dust_days"])),
                    "low": round(float(r["airport_dust_low_visibility_days"])), "pm25": round(float(r["monitor_pm25_mean"]))}
                   for r in rows("data", "seasons.csv")],
        "airport": [{"year": int(r["year"]), "dust": int(r["airport_dust_days"]), "low": int(r["airport_dust_low_visibility_days"])}
                    for r in rows("data", "by_year.csv") if int(r["year"]) >= 1993 and r["airport_dust_days"]],
    }


def main():
    text = "window.AIR=" + json.dumps(pack(), separators=(",", ":")) + ";\n"
    with open(os.path.join(ROOT, "docs", "data.js"), "w", encoding="utf-8") as f:
        f.write(text)
    print("docs/data.js, %d KB" % (len(text) // 1024))


if __name__ == "__main__":
    main()
