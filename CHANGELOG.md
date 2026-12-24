# Changelog

## 1.0.1

- The tables now rebuild byte for byte under old and new library versions (tested with pandas 2.3.3 and 3.1.2, numpy 2.0.2 and 2.4.6). Means are cleaned of floating-point noise and rounded as decimals; before, an exact half could go either way.
- 28 rows of `data/forecast_daily.csv`, 179 rows of `data/cells/forecast_daily_by_cell.csv` and 4 rows of `data/monitor_monthly.csv` move by one unit in the last digit. No other table changes.
- The rank correlation is computed without scipy, which was needed but not listed. Its values are the same.
- The data check rebuilds the tables and fails if any of them differs from the published one.

## 1.0.0

First release: five sources side by side, daily and monthly tables, the average year, trends, six checks, three charts and the dust clock.
