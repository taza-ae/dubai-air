# Data dictionary

Every column of every table. Files are UTF-8 CSV with a header row; an empty cell means no value.

## `data/by_year.csv`

Five sources side by side, one row a year; a cell is empty when the source has no full year.

| Column | Meaning |
|---|---|
| `year` | Year |
| `modelled_pm25` | NASA simulation: PM2.5 (µg/m³), about half too high against the monitor |
| `modelled_dust` | NASA simulation: dust of all sizes (µg/m³) |
| `modelled_aod` | NASA simulation: aerosol optical depth |
| `aod_input` | Satellite sensors behind the optical depth: MODIS to 2021, both in 2022, VIIRS from 2023. Do not compare across the change |
| `aod_mean` | Mean daily aerosol optical depth, CERES SYN1deg |
| `aod_hazy_days` | Days with optical depth of 0.5 or more |
| `aod_very_hazy_days` | Days with optical depth of 1.0 or more |
| `airport_days_well_observed` | Days with airport reports in at least 18 hours |
| `airport_days_with_synoptic_reports` | Days with at least four three-hourly weather (SYNOP) reports; since 2013 light dust is noted almost only in them |
| `airport_dust_days` | Days with dust or sand reported at least once; blank for 2021 and 2022, when the three-hourly reports are missing for ten months |
| `airport_dust_low_visibility_days` | Days with dust and visibility of 5 km or less in the same hour |
| `airport_dust_storm_days` | Days with dust and visibility of 1 km or less in the same hour |
| `airport_haze_only_days` | Days with haze reported and no dust |
| `forecast_pm10` | CAMS forecast model: mean PM10 (µg/m³) |
| `forecast_pm2_5` | CAMS forecast model: mean PM2.5 (µg/m³) |
| `forecast_days_pm10_over_150` | Days with modelled PM10 above 150 µg/m³ (UAE limit) |
| `forecast_days_pm10_over_45` | Days with modelled PM10 above 45 µg/m³ (WHO guideline) |
| `monitor_days` | Good days at the ground monitor |
| `monitor_pm25` | Ground monitor: mean PM2.5 of those days (µg/m³) |
| `monitor_days_pm25_over_15` | Good days above 15 µg/m³ (WHO guideline) |

## `data/seasons.csv`

The average calendar month in each source. Periods: simulation 1991-2019, optical depth 2001-2025, airport 1993-2025, forecast 2023-2025, monitor 2018-2026.

| Column | Meaning |
|---|---|
| `month` | Month, 1 to 12 |
| `modelled_dust` | NASA simulation: dust (µg/m³) |
| `modelled_pm25` | NASA simulation: PM2.5 (µg/m³) |
| `modelled_aod` | NASA simulation: optical depth |
| `aod_mean` | Mean optical depth |
| `aod_hazy_days` | Hazy days (0.5 or more) |
| `aod_very_hazy_days` | Very hazy days (1.0 or more) |
| `airport_dust_days` | Days with dust reported at the airport |
| `airport_dust_low_visibility_days` | Days with dust and visibility of 5 km or less |
| `airport_haze_only_days` | Days with haze and no dust |
| `forecast_pm10_mean` | CAMS model: PM10 (µg/m³) |
| `forecast_pm2_5_mean` | CAMS model: PM2.5 (µg/m³) |
| `forecast_days_pm10_over_150` | Days with modelled PM10 above 150 µg/m³ |
| `monitor_pm25_mean` | Ground monitor: PM2.5 (µg/m³), months with 20 or more good days |

## `data/trends.csv`

Trends of yearly values: Theil-Sen slope and Mann-Kendall test.

| Column | Meaning |
|---|---|
| `series` | Column of by_year.csv |
| `source` | modelled, aod or airport |
| `unit` | Unit |
| `from_year` | First year |
| `to_year` | Last year |
| `years` | Years used |
| `first_5_years_mean` | Mean of the first five |
| `last_5_years_mean` | Mean of the last five |
| `slope_per_decade` | Median change per ten years |
| `p_value` | Two-sided Mann-Kendall p-value; below 0.05 we call the trend clear |

## `data/aod_daily.csv`

Daily aerosol optical depth at 550 nm over Dubai, 2001 on (CERES SYN1deg through NASA POWER).

| Column | Meaning |
|---|---|
| `date` | Local solar day |
| `aod` | Aerosol optical depth: how strongly particles in the air column dim sunlight |

## `data/aod_monthly.csv`

Optical depth and hazy days by month, 2001 on.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `days` | Days with data |
| `aod_mean` | Mean |
| `aod_median` | Median |
| `aod_max` | Highest day |
| `hazy_days` | Days at 0.5 or more |
| `very_hazy_days` | Days at 1.0 or more |
| `days_in_month` | Calendar days |

## `data/airport_monthly.csv`

Dust, haze and visibility at Dubai International by month, 1983 on.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `days_reported` | Days with any report |
| `days_well_observed` | Days with reports in at least 18 hours |
| `days_with_synoptic_reports` | Days with at least four three-hourly weather (SYNOP) reports; since 2013 light dust is noted almost only in them |
| `dust_days` | Days with dust or sand reported |
| `dust_low_visibility_days` | Days with dust and visibility of 5 km or less in the same hour |
| `dust_storm_days` | Days with dust and visibility of 1 km or less in the same hour |
| `haze_only_days` | Days with haze and no dust |
| `low_visibility_days` | Days with visibility of 5 km or less in three hours or more, any cause, fog included |
| `median_visibility_km` | Median of the daily median visibility (km); reports stop at about 10 km |
| `days_in_month` | Calendar days |
| `complete` | yes when the month can be compared: from 2013 on it needs four fifths of its days well observed and with three-hourly reports |

## `data/monitor_daily.csv`

PM2.5 at one ground monitor in Dubai, by day, July 2018 to March 2026.

| Column | Meaning |
|---|---|
| `date` | Local day |
| `hours` | Valid hours |
| `pm25` | Mean PM2.5 (µg/m³) |
| `pm25_peak_hour` | Highest hour (µg/m³) |
| `flag` | ok, short day (fewer than 18 hours) or suspect (April to December 2022) |

## `data/monitor_monthly.csv`

The same by month, good days only.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `days` | Good days |
| `pm25_mean` | Mean PM2.5 (µg/m³) |
| `pm25_median` | Median day (µg/m³) |
| `pm25_max_day` | Highest day (µg/m³) |
| `days_over_15` | Good days above 15 µg/m³ |

## `data/forecast_daily.csv`

CAMS forecast model over Dubai by day, August 2022 on, mean of four cells.

| Column | Meaning |
|---|---|
| `date` | Local day, UTC+4 |
| `pm10` | Mean PM10 (µg/m³) |
| `pm2_5` | Mean PM2.5 (µg/m³) |
| `dust` | Mean dust (µg/m³) |
| `aod` | Mean aerosol optical depth |
| `pm10_peak_hour` | Highest hourly PM10 (µg/m³) |

## `data/forecast_monthly.csv`

The same by month; the first and the running month are not complete.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `days` | Full days |
| `pm10_mean` | Mean PM10 (µg/m³) |
| `pm2_5_mean` | Mean PM2.5 (µg/m³) |
| `dust_mean` | Mean dust (µg/m³) |
| `aod_mean` | Mean optical depth |
| `days_pm10_over_150` | Days with PM10 above 150 µg/m³ |
| `days_pm10_over_45` | Days with PM10 above 45 µg/m³ |
| `days_pm2_5_over_15` | Days with PM2.5 above 15 µg/m³ |
| `hazy_days_aod` | Days with optical depth of 0.5 or more |
| `days_in_month` | Calendar days |

## `data/modelled_monthly.csv`

NASA MERRA-2 GMI simulation by month, 1980 to 2019, mean of four cells; five broken months are blank.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `pm25` | PM2.5 (µg/m³) |
| `pm_total` | All particles of the model, all sizes (µg/m³); not PM10 |
| `dust` | Dust of all sizes (µg/m³) |
| `dust_pm25` | Dust in PM2.5 (µg/m³) |
| `sea_salt` | Sea salt of all sizes (µg/m³) |
| `aod` | Aerosol optical depth |
| `dust_aod` | Part of it from dust |
| `dust_share_of_aod` | The same as a share (0 to 1) |

## `data/threshold_sensitivity.csv`

Day counts at other thresholds, full years only.

| Column | Meaning |
|---|---|
| `source` | aod or forecast |
| `measure` | What is counted |
| `threshold` | Threshold |
| `year` | Year |
| `days` | Days |

## `checks/coverage.csv`

Days or months of data per source and year.

| Column | Meaning |
|---|---|
| `year` | Year |
| `aod_days` | Days of optical depth |
| `forecast_days` | Full days of the forecast model |
| `airport_days_reported` | Days with any airport report |
| `airport_days_well_observed` | Days with reports in at least 18 hours |
| `airport_days_with_synoptic_reports` | Days with at least four three-hourly weather (SYNOP) reports; since 2013 light dust is noted almost only in them |
| `modelled_months` | Months of the simulation |
| `monitor_days_ok` | Good days at the ground monitor |

## `checks/forecast_against_monitor.csv`

Forecast model PM2.5 against the ground monitor on the same days.

| Column | Meaning |
|---|---|
| `year` | Year, or all |
| `days` | Days compared |
| `monitor_mean` | Monitor (µg/m³) |
| `forecast_mean` | Model (µg/m³) |
| `bias` | Model minus monitor (µg/m³) |
| `mean_abs_error` | Mean miss on a day (µg/m³) |
| `correlation` | Pearson correlation |
| `rank_correlation` | Spearman correlation |
| `days_over_15_monitor` | Days above 15 at the monitor |
| `days_over_15_forecast` | Days above 15 in the model |

## `checks/last_checked.csv`

When each live source was last asked, and the newest day it had.

| Column | Meaning |
|---|---|
| `source` | Source asked |
| `looked_on` | Day of the last answer |
| `newest_day` | Newest day in our table |

## `checks/optical_depth_two_sources.csv`

Optical depth of CERES SYN1deg and of the CAMS model on the same days.

| Column | Meaning |
|---|---|
| `year` | Year |
| `days` | Days compared |
| `aod_satellite_era` | Mean, CERES SYN1deg |
| `aod_forecast` | Mean, CAMS model |
| `hazy_days_satellite_era` | Hazy days, CERES SYN1deg |
| `hazy_days_forecast` | Hazy days, CAMS model |
| `daily_correlation` | Correlation by day |

## `checks/same_days.csv`

Model values on days with and without dust reported at the airport.

| Column | Meaning |
|---|---|
| `value` | Model value |
| `split_by` | How days are split |
| `days_yes` | Days with |
| `days_no` | Days without |
| `median_on_yes_days` | Median on days with |
| `median_on_no_days` | Median on days without |
| `from` | First day |
| `to` | Last day |

## `checks/source_defects.csv`

Broken months found in the NASA simulation files.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `cells` | Cells affected |
| `largest_value_ug_m3` | Largest value found (µg/m³) |
| `fields_blanked` | Fields of the source blanked here |

## `checks/sources_compared.csv`

Pairs of sources compared month by month.

| Column | Meaning |
|---|---|
| `a` | First source |
| `b` | Second source |
| `compared` | What is compared |
| `from` | First month |
| `to` | Last month |
| `months` | Months compared |
| `mean_a` | Mean of the first |
| `mean_b` | Mean of the second |
| `correlation` | Pearson correlation |
| `rank_correlation` | Spearman correlation |
| `correlation_without_season` | Correlation after the average year is removed |

## `data/cells/modelled_monthly_by_cell.csv`

The simulation for each of its four cells.

| Column | Meaning |
|---|---|
| `year` | Year |
| `month` | Month |
| `cell` | Cell centre, latitude and longitude |
| `pm25` | PM2.5 (µg/m³) |
| `pm_total` | All particles (µg/m³) |
| `dust` | Dust (µg/m³) |
| `dust_pm25` | Dust in PM2.5 (µg/m³) |
| `sea_salt` | Sea salt (µg/m³) |
| `aod` | Optical depth |
| `dust_aod` | Part from dust |

## `data/cells/forecast_daily_by_cell.csv`

The forecast model for each of its four cells.

| Column | Meaning |
|---|---|
| `date` | Local day |
| `cell` | Cell centre, latitude and longitude |
| `pm10` | PM10 (µg/m³) |
| `pm2_5` | PM2.5 (µg/m³) |
| `dust` | Dust (µg/m³) |
| `aod` | Optical depth |
