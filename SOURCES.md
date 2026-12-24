# Sources and their terms

No source needed a key or an account.

| Source | Terms | How to name it |
|---|---|---|
| **MERRA-2 GMI**, NASA GSFC, monthly aerosol fields. [Project](https://acd-ext.gsfc.nasa.gov/Projects/GEOSCCM/MERRA2GMI/), [server](https://opendap.nccs.nasa.gov/dods/merra2_gmi/) | The project page states no licence. [NASA's general policy](https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-use-guidance) treats data of NASA-led missions as CC0 and asks for credit | NASA GSFC, MERRA-2 GMI. Orbe et al. 2017, [doi:10.1002/2017MS001053](https://doi.org/10.1002/2017MS001053); Strode et al. 2019, [doi:10.1016/j.atmosenv.2018.11.028](https://doi.org/10.1016/j.atmosenv.2018.11.028) |
| **NASA POWER**, daily `AOD_55` from CERES SYN1deg. [POWER](https://power.larc.nasa.gov/) | Open, no licence text on the site; NASA's general policy as above | The data was obtained from the NASA Langley Research Center POWER Project, funded through the NASA Earth Science Division |
| **CAMS global atmospheric composition forecasts**, ECMWF for the European Commission, [doi:10.24381/04a0b097](https://doi.org/10.24381/04a0b097) | CC BY 4.0 | Contains modified Copernicus Atmosphere Monitoring Service information 2022 to 2026. Neither the European Commission nor ECMWF is responsible for any use made of it |
| **Open-Meteo**, the [open bucket](https://registry.opendata.aws/open-meteo/) the CAMS fields are read from | CC BY 4.0 | [Weather data by Open-Meteo.com](https://open-meteo.com/), [doi:10.5281/zenodo.7970649](https://doi.org/10.5281/zenodo.7970649) |
| **NOAA GHCNh**, Global Historical Climatology Network hourly, station AEI0000OMDB, [doi:10.25921/jp3d-3v19](https://doi.org/10.25921/jp3d-3v19). [Product page](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) | NOAA's list of GHCNh sources marks the recent reports of this station (sources 412 and 413) as open access and the older ones (source 223, to early March 2026) as WMO Resolution 40, which can limit passing on raw records. So **no raw record is here**, only our own daily and monthly counts | Menne, M.J. et al. (2023). Global Historical Climatology Network-Hourly (GHCNh). NOAA National Centers for Environmental Information |
| **PM2.5 monitor of the US Department of State in Dubai**, from the [OpenAQ archive](https://registry.opendata.aws/openaq/), location 9339 | Work of the US government. OpenAQ leaves terms to each provider and asks to be cited. Only daily means are here. The readings are preliminary and were not fully verified by their makers | US Department of State through OpenAQ |

Changes made: values were cut to the Dubai cells or station, averaged by day, month and year, and counted against
thresholds. Defects at the source were blanked or flagged as [`METHOD.md`](METHOD.md) describes.

## Limits and guidelines quoted

- UAE Cabinet Decree 12 of 2006, annex 8: PM10, 150 µg/m³ over 24 hours
  ([English copy, FAOLEX](https://faolex.fao.org/docs/pdf/uae185024E.pdf)).
- [WHO global air quality guidelines, 2021](https://www.who.int/publications/i/item/9789240034228): 24-hour PM2.5 of 15
  and PM10 of 45 µg/m³.

## Looked for and not used

- **Dubai Municipality and National Center of Meteorology stations.** The readings are shown on
  [airquality.ncm.gov.ae](https://airquality.ncm.gov.ae/), but we found no download with terms that allow reuse.
- **CAMS reanalysis (EAC4) and MERRA-2 at NASA GES DISC**: both need an account.
