"""The monthly update must not damage days that are already finished. No network, no packages.

Run on 6 January the update reads the files of this year and last. Both archives cut their files by UTC year or by day,
so the first local hours of the older 1 January are missing from what it reads: the day must stay as it was.
"""
import csv
import datetime as dt
import gzip
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import after_update  # noqa: E402
import fetch_monitor  # noqa: E402
import fetch_station  # noqa: E402
import topup  # noqa: E402

COLUMNS = ["DATE", "visibility", "visibility_Quality_Code", "visibility_Report_Type"] + [
    f"pres_wx_MW{i}{x}" for i in "123" for x in ("", "_Report_Type")] + ["REM", "REM_Report_Type"]


def year_file(year, last=None):
    """A GHCNh-like file for one UTC year: a METAR every hour, a SYNOP every third one, dust on 1 January at 21 UTC."""
    out = ["|".join(["STATION"] + COLUMNS)]
    t = dt.datetime(year, 1, 1)
    while t.year == year and (last is None or t < last):
        synop = t.hour % 3 == 0
        row = dict.fromkeys(COLUMNS, "")
        row.update(DATE=t.isoformat(), visibility="9.9", visibility_Quality_Code="1",
                   visibility_Report_Type="FM15", REM_Report_Type="FM12" if synop else "FM15")
        if synop and t.month == 1 and t.day == 1:
            row.update(pres_wx_MW1="DU:06", pres_wx_MW1_Report_Type="FM12")
        out.append("|".join(["AEI0000OMDB"] + [row[c] for c in COLUMNS]))
        t += dt.timedelta(hours=1)
    return "\n".join(out) + "\n"


def table(path):
    with open(path, newline="") as f:
        return {r["date"]: r for r in csv.DictReader(f)}


class Station(unittest.TestCase):
    def test_january_update_keeps_the_first_day_of_last_year(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = {2025: year_file(2025), 2026: year_file(2026), 2027: year_file(2027, dt.datetime(2027, 1, 6, 5))}

            def download(year, cache, force):
                if year not in files:
                    return None
                path = os.path.join(tmp, f"{year}.psv")
                with open(path, "w") as f:
                    f.write(files[year])
                return path

            out = os.path.join(tmp, "airport_daily.csv")
            with mock.patch.object(fetch_station, "download", download), mock.patch("sys.stderr", io.StringIO()):
                args = ["--cache", tmp, "--out", tmp]
                fetch_station.main(args, today=dt.date(2026, 12, 6))
                before = table(out)
                self.assertEqual((before["2026-01-01"]["hours"], before["2026-01-01"]["synoptic_hours"]), ("24", "8"))
                fetch_station.main(args + ["--recent"], today=dt.date(2027, 1, 6))
                once = open(out).read()
                after = table(out)
                fetch_station.main(args + ["--recent"], today=dt.date(2027, 1, 6))
                self.assertEqual(open(out).read(), once, "a second run changed the table")
            for day, row in before.items():
                self.assertEqual(after[day], row, day)
            self.assertEqual(after["2027-01-05"]["hours"], "24")
            self.assertNotIn("2027-01-06", after)

    def test_a_forecast_of_dust_is_not_an_observation(self):
        text = "OMDB 160500Z 10013KT 6000 NSC 37/24 Q0999 BECMG 4000 BLDU"
        self.assertEqual(fetch_station.metar(text), (6000, []))
        self.assertEqual(fetch_station.metar("OMDB 200719Z 25011G21KT 150V290 4000 DU NSC 40/06 Q1003 NOSIG"), (4000, ["DU"]))
        self.assertEqual(fetch_station.metar("MET059METAR OMDB 020400Z 16007KT 130V190 CAVOK 19/12 Q1016 NOSIG=")[0], 9999)
        self.assertEqual(fetch_station.metar("SYN07641194 12560 11304 10229 20187 30161"), (None, None))

        def one(kind, remark):
            row = dict.fromkeys(COLUMNS, "")
            row.update(DATE="2026-08-16T05:00:00", pres_wx_MW1="DU:30", pres_wx_MW1_Report_Type=kind, REM=remark)
            lines = ["|".join(COLUMNS) + "\n", "|".join(row[c] for c in COLUMNS) + "\n"]
            return fetch_station.daily(lines)[dt.date(2026, 8, 16)][9]
        self.assertEqual(one("FM15", text)["codes"], set())
        self.assertEqual(one("FM15", text)["vis"], 6000)
        self.assertEqual(one("FM12", text)["codes"], {"30"})      # a SYNOP code merged into the same line stays


class Monitor(unittest.TestCase):
    def test_january_update_keeps_the_first_day_of_last_year(self):
        # the archive cuts its days in UTC and writes the local clock in the rows
        store = {}
        t = dt.datetime(2025, 12, 30)
        while t < dt.datetime(2027, 1, 5):
            key = f"records/csv.gz/locationid=9339/year={t.year}/month={t.month:02d}/location-9339-{t:%Y%m%d}.csv.gz"
            rows = ["datetime,parameter,value"]
            for h in range(24):
                local = t + dt.timedelta(hours=h + 4)
                rows.append(f"{local.isoformat()}+04:00,pm25,{40 if local.hour < 4 else 20}")
            store[key] = gzip.compress("\n".join(rows).encode())
            t += dt.timedelta(days=1)
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(fetch_monitor, "list_keys", lambda p: [k for k in store if k.startswith(p)]), \
                    mock.patch.object(fetch_monitor, "get", lambda url, tries=5: store[url[len(fetch_monitor.BUCKET):]]), \
                    mock.patch("sys.stderr", io.StringIO()):
                args = ["--cache", os.path.join(tmp, "c"), "--out", tmp]
                fetch_monitor.main(args, today=dt.date(2026, 12, 31))
                out = os.path.join(tmp, "monitor_daily.csv")
                before = table(out)
                self.assertEqual((before["2026-01-01"]["hours"], before["2026-01-01"]["pm25"]), ("24", "23.3"))
                fetch_monitor.main(args + ["--recent"], today=dt.date(2027, 1, 6))
                after = table(out)
        self.assertEqual(after["2026-01-01"], before["2026-01-01"])
        self.assertEqual(after["2025-12-31"], before["2025-12-31"])


class Merge(unittest.TestCase):
    def test_only_an_equal_or_fuller_day_replaces_a_day(self):
        old = {"a": {"hours": "24", "v": 1}, "b": {"hours": "10", "v": 1}, "c": {"hours": "5", "v": 1}}
        new = {"a": {"hours": "20", "v": 2}, "b": {"hours": "24", "v": 2}, "d": {"hours": "1", "v": 2}}
        self.assertEqual({k: r["v"] for k, r in topup.merge_days(old, new).items()}, {"a": 1, "b": 2, "c": 1, "d": 2})

    def test_the_guard_sees_a_thinner_or_missing_day(self):
        before = {"2025-01-01": {"hours": "24"}, "2025-01-02": {"hours": "20"}, "2025-01-03": {"hours": "24"}}
        after = {"2025-01-01": {"hours": "20"}, "2025-01-02": {"hours": "24"}}
        self.assertEqual(after_update.losses(before, after, ("hours",)),
                         ["2025-01-01 hours 24 -> 20", "2025-01-03 disappeared"])
        self.assertEqual(after_update.losses(before, dict(before), ("hours",)), [])


class Log(unittest.TestCase):
    def test_a_silent_source_keeps_its_old_date(self):
        import after_update
        name = after_update.SOURCES["monitor"][0]
        lines = after_update.log_lines("2027-01-06", {"monitor"}, {name: "2026-12-06"}, lambda path: "2026-03-27")
        dates = {r["source"]: r["looked_on"] for r in csv.DictReader(lines)}
        self.assertEqual(dates.pop(name), "2026-12-06")
        self.assertEqual(set(dates.values()), {"2027-01-06"})


if __name__ == "__main__":
    unittest.main()
