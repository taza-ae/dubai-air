"""The page in docs/ says what the tables say. Plain Python 3, no packages."""
import csv
import datetime as dt
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import page_data  # noqa: E402


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(name):
    with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as f:
        return f.read()


def plain(name):
    return re.sub(r"<[^>]+>", "", text(name))


class Page(unittest.TestCase):
    PAGES = ("index.html", "ar.html")

    def test_page_data_are_packed_from_these_tables(self):
        self.assertEqual(json.loads(text("data.js")[len("window.AIR="):-2]), json.loads(json.dumps(page_data.pack())))

    def test_days_unpack_to_the_daily_table(self):
        d, a = page_data.pack(), page_data.ALPHABET
        first, aod = dt.date.fromisoformat(d["first"]), {r["date"]: float(r["aod"]) for r in rows("data", "aod_daily.csv")}
        seen = 0
        for i in range(0, len(d["days"]), 2):
            v = a.index(d["days"][i]) * 64 + a.index(d["days"][i + 1])
            day = (first + dt.timedelta(i // 2)).isoformat()
            if v == page_data.MISSING:
                self.assertNotIn(day, aod)
            else:
                seen += 1
                self.assertAlmostEqual(v / 100, aod[day], places=6)
        self.assertEqual(seen, len(aod))

    def test_numbers_in_the_text(self):
        y = {int(r["year"]): r for r in rows("data", "by_year.csv")}
        ok = [float(r["pm25"]) for r in rows("data", "monitor_daily.csv") if r["flag"] == "ok" and r["date"] < "2026-04"]
        hazy = lambda a, b: sum(float(y[k]["aod_hazy_days"]) for k in range(a, b + 1)) / (b - a + 1)  # noqa: E731
        say = [y[2008]["airport_dust_days"], y[2024]["airport_dust_days"], y[2025]["airport_dust_days"], "{:,}".format(len(ok)),
               "%.0f" % (sum(ok) / len(ok)), "%.0f%%" % (100 * sum(v > 15 for v in ok) / len(ok)), "%.0f" % hazy(2022, 2025), "%.0f" % hazy(2001, 2021)]
        for page in self.PAGES:
            for x in say:
                self.assertRegex(plain(page), r"(?<![\d.,])" + re.escape(x) + r"(?![\d])", page)

    def test_july_or_august_leads_in_24_of_25_years(self):
        months = {}
        for r in rows("data", "aod_monthly.csv"):
            if int(r["year"]) <= 2025:
                months.setdefault(r["year"], {})[int(r["month"])] = int(r["hazy_days"])
        lead = {y: max(m, key=m.get) for y, m in months.items()}
        self.assertEqual(len(lead), 25)
        self.assertEqual({y: m for y, m in lead.items() if m not in (7, 8)}, {"2012": 5})
        for page in self.PAGES:
            self.assertRegex(plain(page), r"24 \S+ (\S+ )?25")

    def test_the_change_of_satellite_is_on_the_page(self):
        self.assertIn("D.change", text("page.js"))
        self.assertIn("April 2022", plain("index.html"))
        self.assertIn("أبريل 2022", plain("ar.html"))

    def test_nothing_is_loaded_from_elsewhere(self):
        for page in self.PAGES:
            for src in re.findall(r"<(?:script|img)[^>]+src=\"([^\"]+)\"|<link rel=\"(?:stylesheet|icon|preload)\" href=\"([^\"]+)\"", text(page)):
                self.assertFalse("".join(src).startswith("http"), src)
        self.assertNotIn("http", text("page.css") + text("page.js").replace("http://www.w3.org/2000/svg", ""))


if __name__ == "__main__":
    unittest.main()
