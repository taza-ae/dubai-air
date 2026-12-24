# Changelog

## 1.1.1

No change to the method. The daily and monthly CAMS forecast tables carry the update made after 1.1.0. The release is archived on Zenodo, so
that this work can be cited by DOI.

## 1.1.0

- The monthly update no longer damages finished days. On 6 January it would have rewritten 1 January of the year before
  from 20 hours instead of 24. A day is now replaced only by one with at least as many reports, and the run stops if any
  finished day would lose some.
- The airport series continues to December 2026. It moved from NOAA's Integrated Surface Database, whose open files
  stopped in August 2025, to its successor GHCNh. Dust days in 2024 are 90, not 88; 2025 has 163.
- Dust counts at the airport for 2021 and 2022 are now blank. Version 1.0 gave 103 and 89: too low, because the
  three-hourly reports that carry light dust are missing for ten months.
- "2025 was the haziest year" is withdrawn. The satellite input of the haze series changed in April 2022, so later years
  cannot be compared with earlier ones. Trends of optical depth end in 2021; `aod_input` names the sensor of each year.
- New page in English and Arabic: pick a month, turn the dust clock by year, see every day as a square.
  https://taza-ae.github.io/dubai-air/
- New columns: `days_with_synoptic_reports` and `complete` in `airport_monthly.csv`, `aod_input` and
  `airport_days_with_synoptic_reports` in `by_year.csv`. New table: `checks/last_checked.csv`.

## 1.0.1

- The tables now rebuild byte for byte under old and new library versions (tested with pandas 2.3.3 and 3.1.2, numpy 2.0.2 and 2.4.6). Means are cleaned of floating-point noise and rounded as decimals; before, an exact half could go either way.
- 28 rows of `data/forecast_daily.csv`, 179 rows of `data/cells/forecast_daily_by_cell.csv` and 4 rows of `data/monitor_monthly.csv` move by one unit in the last digit. No other table changes.
- The rank correlation is computed without scipy, which was needed but not listed. Its values are the same.
- The data check rebuilds the tables and fails if any of them differs from the published one.

## 1.0.0

First release: five sources side by side, daily and monthly tables, the average year, trends, six checks, three charts and the dust clock.
