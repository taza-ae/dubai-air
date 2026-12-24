"""Data checks that run in GitHub Actions. Plain Python 3, no packages: python -m unittest discover -s tests"""
import csv
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def f(x):
    return float(x) if x != "" else None


class Air(unittest.TestCase):
    def test_days_are_unique_and_sorted(self):
        for name, first in (("aod_daily.csv", "2001-01-01"), ("forecast_daily.csv", "2022-08"), ("monitor_daily.csv", "2018-07")):
            d = [r["date"] for r in rows("data", name)]
            self.assertEqual(d, sorted(set(d)), name)
            self.assertTrue(d[0].startswith(first), name)

    def test_values_are_plausible(self):
        for r in rows("data", "aod_daily.csv"):
            self.assertTrue(0 <= float(r["aod"]) < 6, r)
        for r in rows("data", "forecast_daily.csv"):
            self.assertTrue(0 < float(r["pm2_5"]) <= float(r["pm10"]) < 3000, r)
        for r in rows("data", "modelled_monthly.csv"):
            if r["dust"]:
                self.assertTrue(0 < float(r["dust_pm25"]) < float(r["dust"]) <= float(r["pm_total"]) < 5000, r)

    def test_broken_source_months_are_blank(self):
        bad = {(r["year"], r["month"]) for r in rows("checks", "source_defects.csv")}
        blank = {(r["year"], r["month"]) for r in rows("data", "modelled_monthly.csv") if r["pm25"] == ""}
        self.assertEqual(bad, blank)
        self.assertEqual(len(bad), 5)

    def test_hazy_days_follow_from_the_daily_table(self):
        n = {}
        for r in rows("data", "aod_daily.csv"):
            k = (int(r["date"][:4]), int(r["date"][5:7]))
            n[k] = n.get(k, 0) + (float(r["aod"]) >= 0.5)
        for r in rows("data", "aod_monthly.csv"):
            self.assertEqual(n[int(r["year"]), int(r["month"])], int(r["hazy_days"]))

    def test_counts_fit_the_month(self):
        for name in ("aod_monthly.csv", "forecast_monthly.csv", "airport_monthly.csv"):
            for r in rows("data", name):
                for c, v in r.items():
                    if "days" in c:
                        self.assertTrue(0 <= int(float(v)) <= int(r["days_in_month"]), (name, r["year"], r["month"], c))

    def test_airport_counts_are_nested(self):
        for r in rows("data", "airport_monthly.csv"):
            self.assertTrue(int(r["dust_storm_days"]) <= int(r["dust_low_visibility_days"]) <= int(r["dust_days"]), r)

    def test_suspect_monitor_days_stay_out(self):
        d = rows("data", "monitor_daily.csv")
        ok = [r for r in d if r["flag"] == "ok"]
        self.assertFalse([r for r in ok if "2022-04-01" <= r["date"] <= "2022-12-31"])
        self.assertTrue(all(int(r["hours"]) >= 18 for r in ok))
        self.assertEqual(sum(int(r["days"]) for r in rows("data", "monitor_monthly.csv")), len(ok))

    def test_running_year_is_not_a_full_year(self):
        last = rows("data", "forecast_daily.csv")[-1]["date"]
        for r in rows("data", "by_year.csv"):
            if r["year"] == last[:4] and not last.endswith("12-31"):
                self.assertEqual(r["forecast_pm10"], "")

    def test_headline_numbers(self):
        s = {int(r["month"]): r for r in rows("data", "seasons.csv")}
        self.assertEqual(round(float(s[7]["aod_hazy_days"])), 27)
        self.assertTrue(all(float(s[m]["aod_hazy_days"]) < 2 for m in (11, 12, 1)))
        self.assertEqual(max(s, key=lambda m: float(s[m]["aod_hazy_days"])), 7)
        ok = [float(r["pm25"]) for r in rows("data", "monitor_daily.csv") if r["flag"] == "ok" and r["date"] < "2026-04"]
        self.assertAlmostEqual(sum(ok) / len(ok), 41, delta=1)
        y = {r["year"]: r for r in rows("data", "by_year.csv")}
        self.assertEqual((y["2008"]["airport_dust_days"], y["2024"]["airport_dust_days"]), ("240", "90"))
        self.assertEqual((y["2025"]["airport_dust_days"], y["2025"]["airport_dust_low_visibility_days"]), ("163", "40"))


    def test_years_without_three_hourly_reports_are_blank(self):
        """Since 2013 light dust stands almost only in the SYNOP reports; 2021 and 2022 lack ten months of them."""
        for r in rows("data", "by_year.csv"):
            if r["airport_dust_days"] and int(r["year"]) >= 2013:
                self.assertGreaterEqual(int(r["airport_days_with_synoptic_reports"]), 300, r["year"])
        y = {r["year"]: r for r in rows("data", "by_year.csv")}
        for year in ("2021", "2022"):
            for c in ("airport_dust_days", "airport_dust_low_visibility_days", "airport_haze_only_days"):
                self.assertEqual(y[year][c], "", (year, c))

    def test_no_haze_trend_crosses_the_change_of_satellite(self):
        change = json.loads(text("data", "meta.json"))["aod_input_change"]
        self.assertEqual(change, "2022-04")
        for r in rows("data", "trends.csv"):
            if r["series"].startswith("aod_"):
                self.assertLess(int(r["to_year"]), int(change[:4]), r)
        kinds = {r["year"]: r["aod_input"] for r in rows("data", "by_year.csv") if r["aod_mean"]}
        self.assertEqual((kinds["2021"], kinds["2022"], kinds["2023"]), ("MODIS", "both", "VIIRS"))

    def test_the_haziest_year_never_stands_without_its_caveat(self):
        """159 hazy days in 2025 come from another satellite than the years before 2022."""
        for doc in ("README.md", "FACTS.md", "llms.txt"):
            for part in re.split(r"\n\s*\n|\n(?=- |\d+\. )", text(doc)):
                if "159" in part:
                    self.assertIn("2022", part, doc)
                    self.assertIn("satellite", part, doc)


class Repository(unittest.TestCase):
    NAME = "dubai-air"

    def tables(self):
        for base in ("data", "checks"):
            for d, _, files in os.walk(os.path.join(ROOT, base)):
                for f in files:
                    if f.endswith(".csv"):
                        yield os.path.join(d, f)

    def test_every_column_is_described(self):
        c = json.loads(text(".github", "editions", self.NAME, "columns.json"))
        for p in self.tables():
            with open(p, newline="", encoding="utf-8") as f:
                head = next(csv.reader(f))
            self.assertEqual(set(head) - {"year"}, set(c[os.path.basename(p)]["columns"]) - {"year"}, p)

    def test_no_empty_or_ragged_tables(self):
        for p in self.tables():
            with open(p, newline="", encoding="utf-8") as f:
                r = list(csv.reader(f))
            self.assertGreater(len(r), 1, p)
            self.assertEqual({len(x) for x in r}, {len(r[0])}, p)

    def test_local_links_exist(self):
        for doc in ("README.md", "METHOD.md", "SOURCES.md", "LICENSE.md", "docs/index.html", "docs/ar.html"):
            for link in re.findall(r"\]\(([^)#]+)\)|(?:src|srcset)=\"([^\"]+)\"", text(*doc.split("/"))):
                link = link[0] or link[1]
                if not link.startswith("http"):
                    self.assertTrue(os.path.exists(os.path.join(ROOT, os.path.dirname(doc), link)), doc + " -> " + link)

    def test_edition_limits(self):
        e = json.loads(text(".github", "editions", self.NAME, "edition.json"))
        self.assertTrue(6 <= len(e["title"]) <= 50 and 20 <= len(e["subtitle"]) <= 80 and 5 <= len(e["notebook_title"]) <= 50)
        self.assertNotIn(":", e["pretty_name"])
        for c in e["hf_configs"]:
            self.assertTrue(os.path.exists(os.path.join(ROOT, c["data_files"])), c)
        self.assertLess(os.path.getsize(os.path.join(ROOT, e["cover"])), 1000000)


if __name__ == "__main__":
    unittest.main()
