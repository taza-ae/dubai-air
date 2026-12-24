#!/usr/bin/env python3
"""Build every table of dubai-air from the five source extracts in source/.

    python scripts/build.py            # reads source/, writes data/ and checks/

The extracts are made by the fetch_*.py scripts next to this file. Nothing here touches the network.
Sources are kept side by side and never spliced into one series: they measure different things.
"""
import argparse
import calendar
import glob
import json
import math
import os
from decimal import ROUND_HALF_EVEN, Decimal

import numpy as np
import pandas as pd

# ---- thresholds: every "hazy day" count in the tables comes from one of these -----------------------
AOD_HAZY = 0.5            # daily aerosol optical depth at 550 nm
AOD_VERY_HAZY = 1.0
AOD_THRESHOLDS = [0.3, 0.4, 0.5, 0.7, 1.0, 1.5]
PM10_UAE_24H = 150        # micrograms per cubic metre, UAE national 24-hour limit
PM10_WHO_24H = 45         # WHO 2021 guideline, 24-hour
PM25_WHO_24H = 15         # WHO 2021 guideline, 24-hour
PM10_THRESHOLDS = [45, 50, 100, 150, 300]
VIS_LOW_M = 5000          # "low visibility" in the airport counts
VIS_STORM_M = 1000        # WMO: dust storm when dust cuts visibility below 1 km
FULL_DAY_HOURS = 18       # a day with reports in at least this many clock hours is "well observed"
FULL_YEAR_DAYS = 350
LOCAL_OFFSET_HOURS = 4    # Gulf Standard Time
KG_TO_UG = 1e9
MASS_CEILING_KG_M3 = 5e-6   # 5,000 micrograms per cubic metre as a monthly mean: not a real value
# The ground monitor reads several times too high on calm days from April 2022 until its gap ends in January 2023.
# Those months stay in the tables with a flag and are left out of means, seasons and comparisons.
MONITOR_SUSPECT = ("2022-04-01", "2022-12-31")
MONITOR_DAY_HOURS = 18
# Since 2013 the airport's half-hourly METARs rarely mention light dust; the three-hourly SYNOP reports do. From
# 25 August 2021 to 27 June 2022 the archive has no SYNOP reports, so dust is undercounted there. From 2013 a month
# or a year enters a yearly value, a season or a comparison only when enough of its days have both kinds.
SYNOPTIC_NEEDED_FROM = 2013
SYNOPTIC_DAY_REPORTS = 4      # of the usual eight
SYNOPTIC_YEAR_DAYS = 300
SYNOPTIC_MONTH_SHARE = 0.8
# CERES SYN1deg moved from MODIS on Terra and Aqua to VIIRS on NOAA-20 in April 2022: no trend may cross that line.
AOD_INPUT_CHANGE = (2022, 4)
NORMAL_PERIODS = {"modelled": (1991, 2019), "aod": (2001, 2025), "airport": (1993, 2025), "forecast": (2023, 2025)}


def rank_corr(a, b):
    """Spearman rank correlation of two series: Pearson on average ranks, over the rows where both have a value."""
    v = pd.concat([a, b], axis=1).dropna()
    return v.iloc[:, 0].rank().corr(v.iloc[:, 1].rank())


def settle(df):
    """Drop the floating-point noise of a mean (the 16th digit differs between library versions).

    Without this a mean of exactly 41.75 or 45 can land on either side of a rounding step or a threshold.
    """
    df = df.copy()
    for col in df.select_dtypes("float"):
        df[col] = [round(float(v), 9) for v in df[col]]
    return df


def round_decimal(v, d):
    """Decimal rounding, halves to the even digit: the same result under every numpy and pandas."""
    if pd.isna(v):
        return np.nan
    return float(Decimal(repr(round(float(v), 9))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_EVEN))


def write(df, path, digits=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if digits:
        df = df.copy()
        for col, d in digits.items():
            if col in df:
                df[col] = [round_decimal(v, d) for v in df[col]]
    text = df.to_csv(index=False, lineterminator="\n")
    if os.path.exists(path) and open(path).read() == text:
        return
    with open(path, "w") as f:
        f.write(text)


def theil_sen(years, values):
    """Median of pairwise slopes, and the two-sided Mann-Kendall p-value (normal approximation)."""
    x, y = np.asarray(years, float), np.asarray(values, float)
    n = len(x)
    i, j = np.triu_indices(n, 1)
    slope = float(np.median((y[j] - y[i]) / (x[j] - x[i])))
    s = float(np.sign(y[j] - y[i]).sum())
    _, counts = np.unique(y, return_counts=True)
    var = (n * (n - 1) * (2 * n + 5) - (counts * (counts - 1) * (2 * counts + 5)).sum()) / 18
    z = 0.0 if s == 0 or var <= 0 else (s - math.copysign(1, s)) / math.sqrt(var)
    p = math.erfc(abs(z) / math.sqrt(2))
    return slope, p


# ---- 1. modelled monthly fields, 1980-2019 ----------------------------------------------------------
def modelled(src):
    g = pd.read_csv(os.path.join(src, "merra2_gmi_monthly.csv"))
    g["cell"] = g["lat"].map("{:.1f}N".format) + "_" + g["lon"].map("{:.3f}E".format)
    # A handful of monthly files on the server carry impossible surface masses (hundreds of thousands of
    # micrograms per cubic metre) while the optical depth of the same month is normal. They are blanked.
    mass = ["pm25", "pm", "dusmass", "dusmass25", "sssmass"]
    bad = g[(g[mass] > MASS_CEILING_KG_M3).any(axis=1)]
    defects = bad.groupby(["year", "month"]).agg(
        cells=("cell", "size"), largest_value_ug_m3=("pm", lambda v: float(v.max() * KG_TO_UG))).reset_index()
    defects["fields_blanked"] = [
        " ".join(c for c in mass if (bad[(bad.year == y) & (bad.month == m)][c] > MASS_CEILING_KG_M3).any())
        for y, m in zip(defects["year"], defects["month"])]
    for c in mass:
        g.loc[g[c] > MASS_CEILING_KG_M3, c] = np.nan
    out = pd.DataFrame({
        "year": g["year"], "month": g["month"], "cell": g["cell"],
        "pm25": g["pm25"] * KG_TO_UG, "pm_total": g["pm"] * KG_TO_UG,
        "dust": g["dusmass"] * KG_TO_UG, "dust_pm25": g["dusmass25"] * KG_TO_UG,
        "sea_salt": g["sssmass"] * KG_TO_UG, "aod": g["totexttau"], "dust_aod": g["duexttau"],
    })
    area = out.drop(columns="cell").groupby(["year", "month"], as_index=False).mean()
    area["dust_share_of_aod"] = area["dust_aod"] / area["aod"]
    return settle(area), out, defects


# ---- 2. daily aerosol optical depth, 2001 on -----------------------------------------------------------
def aod(src):
    d = pd.read_csv(os.path.join(src, "power_aod_daily.csv"), parse_dates=["date"])
    d = d.rename(columns={"aod_55": "aod"})
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    m = d.groupby(["year", "month"]).agg(
        days=("aod", "size"), aod_mean=("aod", "mean"), aod_median=("aod", "median"), aod_max=("aod", "max"),
        hazy_days=("aod", lambda s: int((s >= AOD_HAZY).sum())),
        very_hazy_days=("aod", lambda s: int((s >= AOD_VERY_HAZY).sum()))).reset_index()
    m["days_in_month"] = [calendar.monthrange(y, mo)[1] for y, mo in zip(m["year"], m["month"])]
    return d, settle(m)


# ---- 3. forecast model (CAMS), hourly from August 2022 ---------------------------------------------------
def forecast(src):
    h = pd.concat([pd.read_csv(p, parse_dates=["time"])
                   for p in sorted(glob.glob(os.path.join(src, "cams_hourly_*.csv.gz")))], ignore_index=True)
    h["date"] = (h["time"] + pd.Timedelta(hours=LOCAL_OFFSET_HOURS)).dt.floor("D")
    cells = h.groupby(["date", "cell"]).agg(hours=("pm10", "size"), pm10=("pm10", "mean"), pm2_5=("pm2_5", "mean"),
                                           dust=("dust", "mean"), aod=("aod", "mean")).reset_index()
    cells = cells[cells["hours"] == 24]
    hourly_area = h.groupby("time", as_index=False)[["pm10", "pm2_5", "dust", "aod"]].mean()
    hourly_area = settle(hourly_area)
    hourly_area["date"] = (hourly_area["time"] + pd.Timedelta(hours=LOCAL_OFFSET_HOURS)).dt.floor("D")
    d = hourly_area.groupby("date").agg(hours=("pm10", "size"), pm10=("pm10", "mean"), pm2_5=("pm2_5", "mean"),
                                        dust=("dust", "mean"), aod=("aod", "mean"),
                                        pm10_peak_hour=("pm10", "max")).reset_index()
    d = settle(d[d["hours"] == 24].drop(columns="hours"))
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    m = d.groupby(["year", "month"]).agg(
        days=("pm10", "size"), pm10_mean=("pm10", "mean"), pm2_5_mean=("pm2_5", "mean"),
        dust_mean=("dust", "mean"), aod_mean=("aod", "mean"),
        days_pm10_over_150=("pm10", lambda s: int((s > PM10_UAE_24H).sum())),
        days_pm10_over_45=("pm10", lambda s: int((s > PM10_WHO_24H).sum())),
        days_pm2_5_over_15=("pm2_5", lambda s: int((s > PM25_WHO_24H).sum())),
        hazy_days_aod=("aod", lambda s: int((s >= AOD_HAZY).sum()))).reset_index()
    m["days_in_month"] = [calendar.monthrange(y, mo)[1] for y, mo in zip(m["year"], m["month"])]
    return d, settle(m), cells.drop(columns="hours")


# ---- 4. airport observer, 1983 on -------------------------------------------------------------------------
def airport(src):
    d = pd.read_csv(os.path.join(src, "airport_daily.csv"), parse_dates=["date"])
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    d["full"] = d["hours"] >= FULL_DAY_HOURS
    d["synoptic"] = d["synoptic_hours"] >= SYNOPTIC_DAY_REPORTS
    d["dust_day"] = d["dust_hours"] >= 1
    d["dust_low_vis_day"] = d["dust_hours_vis_le_5km"] >= 1
    d["dust_storm_day"] = d["dust_hours_vis_le_1km"] >= 1
    d["haze_day"] = (d["haze_hours"] >= 1) & ~d["dust_day"]
    d["low_vis_day"] = d["hours_vis_le_5km"] >= 3
    m = d.groupby(["year", "month"]).agg(
        days_reported=("hours", "size"), days_well_observed=("full", "sum"),
        days_with_synoptic_reports=("synoptic", "sum"),
        dust_days=("dust_day", "sum"), dust_low_visibility_days=("dust_low_vis_day", "sum"),
        dust_storm_days=("dust_storm_day", "sum"), haze_only_days=("haze_day", "sum"),
        low_visibility_days=("low_vis_day", "sum"),
        median_visibility_km=("median_vis_m", lambda s: s.median() / 1000)).reset_index()
    m["days_in_month"] = [calendar.monthrange(y, mo)[1] for y, mo in zip(m["year"], m["month"])]
    enough = m["days_in_month"] * SYNOPTIC_MONTH_SHARE
    whole = (m["days_reported"] == m["days_in_month"]) & (
        (m["year"] < SYNOPTIC_NEEDED_FROM)
        | ((m["days_with_synoptic_reports"] >= enough) & (m["days_well_observed"] >= enough)))
    m["complete"] = np.where(whole, "yes", "no")
    return d, m


# ---- 5. ground monitor, July 2018 to March 2026 -------------------------------------------------------------
def monitor(src):
    d = pd.read_csv(os.path.join(src, "monitor_daily.csv"), parse_dates=["date"])
    d["flag"] = np.where((d["date"] >= MONITOR_SUSPECT[0]) & (d["date"] <= MONITOR_SUSPECT[1]), "suspect",
                         np.where(d["hours"] < MONITOR_DAY_HOURS, "short day", "ok"))
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    ok = d[d["flag"] == "ok"]
    m = ok.groupby(["year", "month"]).agg(days=("pm25", "size"), pm25_mean=("pm25", "mean"),
                                          pm25_median=("pm25", "median"), pm25_max_day=("pm25", "max"),
                                          days_over_15=("pm25", lambda s: int((s > PM25_WHO_24H).sum()))).reset_index()
    return d, settle(m)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="source")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    D, C = os.path.join(a.out, "data"), os.path.join(a.out, "checks")

    mod, mod_cells, defects = modelled(a.source)
    aod_d, aod_m = aod(a.source)
    fc_d, fc_m, fc_cells = forecast(a.source)
    air_d, air_m = airport(a.source)
    mon_d, mon_m = monitor(a.source)

    ug = {c: 1 for c in ("pm25", "pm_total", "dust", "dust_pm25", "sea_salt", "pm10", "pm2_5", "pm10_peak_hour",
                         "pm10_mean", "pm2_5_mean", "dust_mean")}
    od = {c: 3 for c in ("aod", "dust_aod", "dust_share_of_aod", "aod_mean", "aod_median", "aod_max")}
    write(mod, f"{D}/modelled_monthly.csv", {**ug, **od})
    write(mod_cells, f"{D}/cells/modelled_monthly_by_cell.csv", {**ug, **od})
    write(aod_d[["date", "aod"]].assign(date=aod_d["date"].dt.strftime("%Y-%m-%d")), f"{D}/aod_daily.csv")
    write(aod_m, f"{D}/aod_monthly.csv", od)
    write(fc_d.drop(columns=["year", "month"]).assign(date=fc_d["date"].dt.strftime("%Y-%m-%d")),
          f"{D}/forecast_daily.csv", {**ug, **od})
    write(fc_m, f"{D}/forecast_monthly.csv", {**ug, **od})
    write(fc_cells.assign(date=fc_cells["date"].dt.strftime("%Y-%m-%d")), f"{D}/cells/forecast_daily_by_cell.csv",
          {**ug, **od})
    write(mon_d.assign(date=mon_d["date"].dt.strftime("%Y-%m-%d"))[["date", "hours", "pm25", "pm25_peak_hour", "flag"]],
          f"{D}/monitor_daily.csv")
    write(mon_m, f"{D}/monitor_monthly.csv", {"pm25_mean": 1, "pm25_median": 1, "pm25_max_day": 1})
    write(air_m, f"{D}/airport_monthly.csv", {"median_visibility_km": 1})

    # ---- by year: one row per calendar year, a cell is empty when that source has no full year ----------
    years = pd.DataFrame({"year": range(1980, int(max(aod_d["year"].max(), fc_d["year"].max())) + 1)})
    # a year with a blanked month gets no yearly mass value: eleven months would bias it
    whole = lambda v: v.mean() if v.notna().all() else np.nan
    y_mod = mod.groupby("year").agg(modelled_pm25=("pm25", whole), modelled_dust=("dust", whole),
                                    modelled_aod=("aod", "mean")).reset_index()
    ya = aod_d.groupby("year").agg(n=("aod", "size"), aod_mean=("aod", "mean"),
                                   aod_hazy_days=("aod", lambda s: int((s >= AOD_HAZY).sum())),
                                   aod_very_hazy_days=("aod", lambda s: int((s >= AOD_VERY_HAZY).sum()))).reset_index()
    ya = ya[ya["n"] >= FULL_YEAR_DAYS].drop(columns="n")
    yp = air_d.groupby("year").agg(n=("full", "sum"), airport_days_with_synoptic_reports=("synoptic", "sum"),
                                   airport_dust_days=("dust_day", "sum"),
                                   airport_dust_low_visibility_days=("dust_low_vis_day", "sum"),
                                   airport_dust_storm_days=("dust_storm_day", "sum"),
                                   airport_haze_only_days=("haze_day", "sum")).reset_index()
    yp = yp.rename(columns={"n": "airport_days_well_observed"})
    yp = yp[air_d.groupby("year")["hours"].size().values >= FULL_YEAR_DAYS]
    short = (yp["year"] >= SYNOPTIC_NEEDED_FROM) & (yp["airport_days_with_synoptic_reports"] < SYNOPTIC_YEAR_DAYS)
    counts = [c for c in yp.columns if c.startswith("airport_dust") or c == "airport_haze_only_days"]
    yp[counts] = yp[counts].astype("float").mask(short)      # an undercount is left empty, not printed as a low value
    yf = fc_d.groupby("year").agg(n=("pm10", "size"), forecast_pm10=("pm10", "mean"), forecast_pm2_5=("pm2_5", "mean"),
                                  forecast_days_pm10_over_150=("pm10", lambda s: int((s > PM10_UAE_24H).sum())),
                                  forecast_days_pm10_over_45=("pm10", lambda s: int((s > PM10_WHO_24H).sum()))
                                  ).reset_index()
    last_day = fc_d["date"].max()
    if (last_day.month, last_day.day) != (12, 31):      # the running year is not a full year yet
        yf = yf[yf["year"] != last_day.year]
    yf = yf[yf["n"] >= FULL_YEAR_DAYS].drop(columns="n")
    ok = mon_d[mon_d["flag"] == "ok"]
    ym = ok.groupby("year").agg(monitor_days=("pm25", "size"), monitor_pm25=("pm25", "mean"),
                                monitor_days_pm25_over_15=("pm25", lambda s: int((s > PM25_WHO_24H).sum()))).reset_index()
    ym = ym[ym["monitor_days"] >= 300]        # most of the year, every season present
    by_year = years.merge(y_mod, "left").merge(ya, "left").merge(yp, "left").merge(yf, "left").merge(ym, "left")
    by_year = settle(by_year)
    change = AOD_INPUT_CHANGE[0]
    by_year["aod_input"] = ["" if pd.isna(v) else "MODIS" if y < change else "VIIRS" if y > change else "both"
                            for y, v in zip(by_year["year"], by_year["aod_mean"])]
    by_year.insert(by_year.columns.get_loc("aod_mean"), "aod_input", by_year.pop("aod_input"))
    for c in by_year.columns:
        if c.endswith("_days") or "_days_" in c:
            by_year[c] = by_year[c].astype("Int64")
    write(by_year, f"{D}/by_year.csv", {"modelled_pm25": 1, "modelled_dust": 1, "modelled_aod": 3, "aod_mean": 3,
                                        "forecast_pm10": 1, "forecast_pm2_5": 1, "monitor_pm25": 1})

    # ---- seasons: the average calendar month over a fixed stretch of years, per source ------------------
    def normal(m, key, cols):
        a0, a1 = NORMAL_PERIODS[key]
        s = m[(m["year"] >= a0) & (m["year"] <= a1)]
        if "complete" in s:
            s = s[s["complete"] == "yes"]
        elif "days_in_month" in s:
            s = s[s["days"] == s["days_in_month"]]
        return s.groupby("month")[cols].mean()
    se = pd.concat([
        normal(mod, "modelled", ["dust", "pm25", "aod"]).add_prefix("modelled_"),
        normal(aod_m, "aod", ["aod_mean", "hazy_days", "very_hazy_days"]).rename(
            columns={"hazy_days": "aod_hazy_days", "very_hazy_days": "aod_very_hazy_days"}),
        normal(air_m, "airport", ["dust_days", "dust_low_visibility_days", "haze_only_days"]).add_prefix("airport_"),
        normal(fc_m, "forecast", ["pm10_mean", "pm2_5_mean", "days_pm10_over_150"]).add_prefix("forecast_"),
        mon_m[mon_m["days"] >= 20].groupby("month")[["pm25_mean"]].mean().add_prefix("monitor_"),
    ], axis=1).reset_index()
    write(se, f"{D}/seasons.csv", {c: (3 if "aod" in c and "days" not in c else 1) for c in se.columns if c != "month"})

    # ---- trends: Theil-Sen slope and Mann-Kendall test on yearly values -----------------------------------
    rows = []
    def trend(name, source, unit, frame, col, y0, y1):
        s = frame[(frame["year"] >= y0) & (frame["year"] <= y1)].dropna(subset=[col])
        slope, p = theil_sen(s["year"], s[col].astype(float))
        rows.append({"series": name, "source": source, "unit": unit, "from_year": y0, "to_year": y1,
                     "years": len(s), "first_5_years_mean": s[col].astype(float).head(5).mean(),
                     "last_5_years_mean": s[col].astype(float).tail(5).mean(),
                     "slope_per_decade": slope * 10, "p_value": p})
    trend("modelled_dust", "modelled", "ug/m3", by_year, "modelled_dust", 1980, 2019)
    trend("modelled_pm25", "modelled", "ug/m3", by_year, "modelled_pm25", 1980, 2019)
    trend("modelled_aod", "modelled", "optical depth", by_year, "modelled_aod", 1980, 2019)
    trend("modelled_dust", "modelled", "ug/m3", by_year, "modelled_dust", 2001, 2019)
    last_aod = AOD_INPUT_CHANGE[0] - 1        # the last year on the same satellite input
    trend("aod_mean", "aod", "optical depth", by_year, "aod_mean", 2001, last_aod)
    trend("aod_hazy_days", "aod", "days a year", by_year, "aod_hazy_days", 2001, last_aod)
    trend("aod_hazy_days", "aod", "days a year", by_year, "aod_hazy_days", 2001, 2012)
    trend("aod_hazy_days", "aod", "days a year", by_year, "aod_hazy_days", 2012, last_aod)
    last_air = int(yp.dropna(subset=["airport_dust_days"])["year"].max())
    for col in ("airport_dust_days", "airport_dust_low_visibility_days"):
        trend(col, "airport", "days a year", by_year, col, 1993, last_air)
        trend(col, "airport", "days a year", by_year, col, 1993, 2008)
        trend(col, "airport", "days a year", by_year, col, 2008, last_air)
    tr = pd.DataFrame(rows)
    write(tr, f"{D}/trends.csv", {"first_5_years_mean": 3, "last_5_years_mean": 3, "slope_per_decade": 3, "p_value": 4})

    # ---- threshold sensitivity -----------------------------------------------------------------------------
    full_aod = aod_d[aod_d["year"].isin(ya["year"])]
    ts = [{"source": "aod", "measure": "daily aerosol optical depth at or above", "threshold": t, "year": int(y),
           "days": int((g["aod"] >= t).sum())} for t in AOD_THRESHOLDS for y, g in full_aod.groupby("year")]
    full_fc = fc_d[fc_d["year"].isin(yf["year"])]
    ts += [{"source": "forecast", "measure": "24-hour mean PM10 above (ug/m3)", "threshold": t, "year": int(y),
            "days": int((g["pm10"] > t).sum())} for t in PM10_THRESHOLDS for y, g in full_fc.groupby("year")]
    write(pd.DataFrame(ts), f"{D}/threshold_sensitivity.csv")

    # ---- checks: how far the sources agree where they overlap ---------------------------------------------
    def compare(name_a, a_, name_b, b_, what):
        j = a_.merge(b_, on=["year", "month"]).dropna()
        j.columns = ["year", "month", "a", "b"]
        anom = j.copy()
        for c in ("a", "b"):
            anom[c] = j[c] - j.groupby("month")[c].transform("mean")
        return {"a": name_a, "b": name_b, "compared": what, "from": f"{j.year.min()}-{j.month.iloc[0]:02d}",
                "to": f"{j.year.max()}-{j.month.iloc[-1]:02d}", "months": len(j),
                "mean_a": j["a"].mean(), "mean_b": j["b"].mean(),
                "correlation": j["a"].corr(j["b"]), "rank_correlation": rank_corr(j["a"], j["b"]),
                "correlation_without_season": anom["a"].corr(anom["b"])}
    full_air = air_m[air_m["complete"] == "yes"]
    full_fc_m = fc_m[fc_m["days"] == fc_m["days_in_month"]]
    full_aod_m = aod_m[aod_m["days"] == aod_m["days_in_month"]]
    k = ["year", "month"]
    cmp_rows = [
        compare("modelled aod", mod[k + ["aod"]], "satellite-era aod", full_aod_m[k + ["aod_mean"]], "monthly mean optical depth"),
        compare("forecast aod", full_fc_m[k + ["aod_mean"]], "satellite-era aod", full_aod_m[k + ["aod_mean"]], "monthly mean optical depth"),
        compare("airport dust days", full_air[k + ["dust_days"]], "satellite-era aod hazy days", full_aod_m[k + ["hazy_days"]], "days a month"),
        compare("airport low-visibility dust days", full_air[k + ["dust_low_visibility_days"]], "satellite-era aod hazy days", full_aod_m[k + ["hazy_days"]], "days a month"),
        compare("airport dust days", full_air[k + ["dust_days"]], "modelled dust", mod[k + ["dust"]], "days a month against ug/m3"),
        compare("airport low-visibility dust days", full_air[k + ["dust_low_visibility_days"]], "forecast pm10", full_fc_m[k + ["pm10_mean"]], "days a month against ug/m3"),
        compare("forecast pm10", full_fc_m[k + ["pm10_mean"]], "satellite-era aod", full_aod_m[k + ["aod_mean"]], "ug/m3 against optical depth"),
    ]
    good_mon = mon_m[mon_m["days"] >= 20]
    cmp_rows += [
        compare("forecast pm2.5", full_fc_m[k + ["pm2_5_mean"]], "ground monitor pm2.5", good_mon[k + ["pm25_mean"]], "ug/m3, monthly mean"),
        compare("modelled pm2.5", mod[k + ["pm25"]], "ground monitor pm2.5", good_mon[k + ["pm25_mean"]], "ug/m3, monthly mean"),
        compare("satellite-era aod", full_aod_m[k + ["aod_mean"]], "ground monitor pm2.5", good_mon[k + ["pm25_mean"]], "optical depth against ug/m3"),
    ]
    write(pd.DataFrame(cmp_rows), f"{C}/sources_compared.csv",
          {"mean_a": 3, "mean_b": 3, "correlation": 3, "rank_correlation": 3, "correlation_without_season": 3})

    # the same days seen two ways: airport dust report against forecast PM10 and against optical depth
    seen = air_d[(air_d["year"] < SYNOPTIC_NEEDED_FROM) | (air_d["synoptic"] & air_d["full"])]
    j = seen[["date", "dust_day", "dust_low_vis_day"]].merge(fc_d[["date", "pm10"]], on="date")
    j2 = seen[["date", "dust_day", "dust_low_vis_day"]].merge(aod_d[["date", "aod"]], on="date")
    day_rows = []
    for label, frame, col in (("forecast pm10 (ug/m3)", j, "pm10"), ("aerosol optical depth", j2, "aod")):
        for flag, name in (("dust_day", "airport reported dust"), ("dust_low_vis_day", "airport reported dust with visibility 5 km or less")):
            yes, no = frame[frame[flag]][col], frame[~frame[flag]][col]
            day_rows.append({"value": label, "split_by": name, "days_yes": len(yes), "days_no": len(no),
                             "median_on_yes_days": yes.median(), "median_on_no_days": no.median(),
                             "from": frame["date"].min().strftime("%Y-%m-%d"), "to": frame["date"].max().strftime("%Y-%m-%d")})
    write(pd.DataFrame(day_rows), f"{C}/same_days.csv", {"median_on_yes_days": 3, "median_on_no_days": 3})

    # forecast PM2.5 against the ground monitor, day by day
    jm = ok[["date", "year", "pm25"]].merge(fc_d[["date", "pm2_5"]], on="date")
    rows_g = []
    for label, g in [(str(y), g) for y, g in jm.groupby("year")] + [("all", jm)]:
        diff = g["pm2_5"] - g["pm25"]
        rows_g.append({"year": label, "days": len(g), "monitor_mean": g["pm25"].mean(), "forecast_mean": g["pm2_5"].mean(),
                       "bias": diff.mean(), "mean_abs_error": diff.abs().mean(), "correlation": g["pm25"].corr(g["pm2_5"]),
                       "rank_correlation": rank_corr(g["pm25"], g["pm2_5"]),
                       "days_over_15_monitor": int((g["pm25"] > PM25_WHO_24H).sum()),
                       "days_over_15_forecast": int((g["pm2_5"] > PM25_WHO_24H).sum())})
    write(pd.DataFrame(rows_g), f"{C}/forecast_against_monitor.csv",
          {"monitor_mean": 1, "forecast_mean": 1, "bias": 1, "mean_abs_error": 1, "correlation": 3, "rank_correlation": 3})

    # the two optical-depth sources on the same days
    jj = aod_d[["date", "aod"]].merge(fc_d[["date", "aod"]], on="date", suffixes=("_satellite_era", "_forecast"))
    jj["year"] = jj["date"].dt.year
    yy = jj.groupby("year").agg(days=("date", "size"), aod_satellite_era=("aod_satellite_era", "mean"),
                                aod_forecast=("aod_forecast", "mean"),
                                hazy_days_satellite_era=("aod_satellite_era", lambda v: int((v >= AOD_HAZY).sum())),
                                hazy_days_forecast=("aod_forecast", lambda v: int((v >= AOD_HAZY).sum())),
                                daily_correlation=("aod_satellite_era", lambda v: v.corr(jj.loc[v.index, "aod_forecast"]))
                                ).reset_index()
    write(yy, f"{C}/optical_depth_two_sources.csv", {"aod_satellite_era": 3, "aod_forecast": 3, "daily_correlation": 3})

    write(defects, f"{C}/source_defects.csv", {"largest_value_ug_m3": 0})

    cov = pd.concat([
        aod_d.groupby("year").size().rename("aod_days"),
        fc_d.groupby("year").size().rename("forecast_days"),
        air_d.groupby("year")["hours"].size().rename("airport_days_reported"),
        air_d.groupby("year")["full"].sum().rename("airport_days_well_observed"),
        air_d.groupby("year")["synoptic"].sum().rename("airport_days_with_synoptic_reports"),
        mod.groupby("year").size().rename("modelled_months"),
        ok.groupby("year").size().rename("monitor_days_ok"),
    ], axis=1).reset_index().rename(columns={"index": "year"}).sort_values("year")
    for c in cov.columns:
        cov[c] = cov[c].astype("Int64")
    write(cov, f"{C}/coverage.csv")

    meta = {
        "name": "dubai-air",
        "place": "Dubai, United Arab Emirates",
        "thresholds": {"aod_hazy": AOD_HAZY, "aod_very_hazy": AOD_VERY_HAZY, "pm10_uae_24h_ug_m3": PM10_UAE_24H,
                       "pm10_who_24h_ug_m3": PM10_WHO_24H, "pm2_5_who_24h_ug_m3": PM25_WHO_24H,
                       "low_visibility_m": VIS_LOW_M, "dust_storm_visibility_m": VIS_STORM_M,
                       "well_observed_day_hours": FULL_DAY_HOURS},
        "monitor_suspect_period": list(MONITOR_SUSPECT),
        "aod_input_change": "%d-%02d" % AOD_INPUT_CHANGE,
        "normal_periods": {k_: list(v) for k_, v in NORMAL_PERIODS.items()},
        "local_day_utc_offset_hours": LOCAL_OFFSET_HOURS,
        "coverage": {
            "modelled": [f"{mod.year.min()}-01", f"{mod.year.max()}-12"],
            "aod": [aod_d["date"].min().strftime("%Y-%m-%d"), aod_d["date"].max().strftime("%Y-%m-%d")],
            "forecast": [fc_d["date"].min().strftime("%Y-%m-%d"), fc_d["date"].max().strftime("%Y-%m-%d")],
            "monitor": [mon_d["date"].min().strftime("%Y-%m-%d"), mon_d["date"].max().strftime("%Y-%m-%d")],
            "airport": [air_d["date"].min().strftime("%Y-%m-%d"), air_d["date"].max().strftime("%Y-%m-%d")],
        },
        "modelled_cells": sorted(mod_cells["cell"].unique()), "forecast_cells": sorted(fc_cells["cell"].unique()),
        "rows": {"aod_daily": len(aod_d), "forecast_daily": len(fc_d), "airport_days": len(air_d), "modelled_months": len(mod)},
    }
    text = json.dumps(meta, indent=2) + "\n"
    p = f"{D}/meta.json"
    if not os.path.exists(p) or open(p).read() != text:
        open(p, "w").write(text)
    print(json.dumps(meta["coverage"]))


if __name__ == "__main__":
    main()
