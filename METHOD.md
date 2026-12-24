# Method

## Five sources, five meanings

| Column prefix | What it is | What a value covers |
|---|---|---|
| `modelled_` | MERRA-2 GMI, a NASA simulation of the atmosphere driven by past weather. Its aerosols are **not** corrected with observations | mean of four cells of 0.5° × 0.625° around Dubai |
| `aod_` | Aerosol optical depth at 550 nm of CERES SYN1deg, read through NASA POWER: a model fed with satellite data, MODIS to April 2022 and VIIRS after | the 1° cell that holds 25.2 N, 55.3 E |
| `airport_` | Hourly weather reports of Dubai International (NOAA GHCNh, station AEI0000OMDB) | the airport |
| `forecast_` | Copernicus CAMS global forecasts, the newest run for each hour, read through Open-Meteo's open bucket | mean of four 0.4° cells, 24.8 to 25.2 N, 55.2 to 55.6 E |
| `monitor_` | Hourly PM2.5 of the US Department of State monitor in Dubai, read from the OpenAQ archive (location 9339) | one spot, 25.258 N, 55.309 E |

They are never joined into one series.

## Days

A day is a local day, UTC+4, except in the optical-depth source, which uses local solar days. A forecast day needs all
24 hours. A monitor day needs 18. A yearly value needs at least 350 days (300 for the monitor).

## What counts as hazy, dusty, over the limit

| Count | Rule |
|---|---|
| `aod_hazy_days` | daily optical depth of 0.5 or more |
| `aod_very_hazy_days` | 1.0 or more |
| `airport_dust_days` | at least one hour with a dust or sand code (WMO present weather 06 to 09 and 30 to 35) |
| `airport_dust_low_visibility_days` | such an hour with visibility of 5 km or less |
| `airport_dust_storm_days` | such an hour with visibility of 1 km or less |
| `airport_haze_only_days` | at least one hour with code 05 (haze) and none with dust |
| `forecast_days_pm10_over_150` | 24-hour mean PM10 above 150 µg/m³, the UAE limit in Cabinet Decree 12 of 2006 |
| `forecast_days_pm10_over_45` | above 45 µg/m³, the WHO 2021 daily guideline |
| `..._over_15` | 24-hour mean PM2.5 above 15 µg/m³, the WHO 2021 daily guideline |

WHO words its daily guidelines as a level that may be passed on three or four days a year. The UAE decree has no limit
for PM2.5. The 0.5 line for haze is our choice; `data/threshold_sensitivity.csv` has the counts at 0.3 to 1.5.

## Cleaning

- **NASA simulation.** Five monthly files on the server hold surface masses of 200,000 to 700,000 µg/m³, while optical
  depth in the same month is normal: July 1986, January 1991, April 1998, February 2000 and June 2015. A second request
  returned the same values. Masses above 5,000 µg/m³ are blanked, and those years have no yearly mean.
- **Monitor.** From April to December 2022 it reads two to five times its usual level, also on days when the airport saw
  9 km and more. These days are flagged `suspect`. Hours below 0 or above 1,000 µg/m³ are dropped. Days with fewer
  than 18 hours are flagged `short day`. Only `ok` days enter any mean.
- **Airport.** Two reports in one clock hour count once, so half-hourly years do not count double. The archive also
  turns the forecast at the end of a report ("becoming 4000 m, blowing dust") into present weather; we leave it out.

## The airport archive changed in version 1.1.0

NOAA stopped updating the open files of its Integrated Surface Database for this station on 25 August 2025. The same
reports continue in its successor, GHCNh, so the whole series from 1983 now comes from there. The two were compared on
15,567 common days: the yearly number of dust days is the same in 41 of 43 years, 105 against 103 in 2021 and 90 against
88 in 2024. Most differences come from reports the new archive has and the old one lacked.

**Three-hourly reports.** Dubai International sends aviation reports every half hour and weather-service reports
(SYNOP) every three hours. Since 2013 light dust is noted almost only in the second kind. A year or a month therefore
counts dust days only if it has enough of them: 300 days in the year, four fifths of the month, each with at least four.
2021 (233 days) and 2022 (187 days) do not, and stay blank.

## The satellite input changed in April 2022

`aod_` values come from CERES SYN1deg. NASA's
[notice of 23 September 2025](https://www.earthdata.nasa.gov/data/alerts-outages/ceres-edition-4b-level-3-syn1-deg-data-product-released)
(read on 24 December 2026) says the product switches from Terra and Aqua to NOAA-20 from April 2022, and that aerosol
comes from the MODIS or VIIRS imagers and a transport model. The mean number of hazy days a year goes from 105 in 2001 to
2021 to 149 in 2022 to 2025, while dust days at the airport do not rise. We treat the two periods as different records:
`aod_input` in `data/by_year.csv` names the sensor, and trends in optical depth stop in 2021. NASA POWER does not say
which edition of the product it serves, so this is the likely cause of the jump, not a proven one.

## Trends

`data/trends.csv` gives the Theil-Sen slope (the median of all pairwise slopes) of yearly values and the p-value of the
Mann-Kendall test. We call a trend clear below 0.05. Splits at 2008 and 2012 were chosen after seeing the data, so read
their p-values as a description, not a proof.

## Tests between sources

`checks/sources_compared.csv` compares months. `correlation_without_season` removes the average year first: it shows how
well two sources agree on unusual months, and it is much lower than the plain correlation. `checks/same_days.csv` splits
model days by what the airport reported. `checks/forecast_against_monitor.csv` compares PM2.5 day by day.

A useful outside check: 14 stations of Dubai Municipality give PM10 peaks in July and monthly peaks of roughly 90 to
110 µg/m³ for 2013 to 2021 ([Akasha et al. 2024](https://doi.org/10.1016/j.aeaoa.2024.100246)). The forecast model here
gives 180 in July, so its PM10 level is probably too high in summer.

## Rebuild it

```bash
pip install -r requirements.txt
python scripts/build.py            # from the extracts in source/, no network
python scripts/figures.py
python -m unittest discover -s tests
```

To fetch the extracts again:

```bash
python scripts/fetch_power.py
python scripts/fetch_cams.py
python scripts/fetch_monitor.py
python scripts/fetch_station.py
python scripts/fetch_merra2_gmi.py   # slow: about an hour, and it never changes
```

A workflow runs the first four each month. A finished day is replaced only by one that rests on at least as many
reports, and the run stops if any finished day would lose some. `checks/last_checked.csv` keeps the date of the last answer
of each source. Pictures use the Geist typeface (SIL
Open Font Licence); without it the script falls back to DejaVu Sans.
