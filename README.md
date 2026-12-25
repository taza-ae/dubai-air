<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=readme-cover"><img src="img/cover.jpg" alt="Dubai air by Taza: an octopus in a white headband wipes golden desert dust off a large window with a white cloth, opening a clear arc of blue sky." width="100%"></a>
</p>

# Dubai air: dust season, haze and air quality data

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604590.svg)](https://doi.org/10.5281/zenodo.25604590)

**July is Dubai's haziest month: 27 of its 31 days are hazy on average, against about one a month from November to
January. The one open ground monitor in the city averaged 41 µg/m³ of fine particles (PM2.5) over 2,029 days
between 2018 and 2026.**

When is dust season in Dubai, and how clean is the air? This is open air quality data for Dubai as CSV, by month and by
day, from five open sources kept side by side: a satellite-fed record of haze since 2001, the airport's own weather
reports since 1983, a ground monitor since 2018, a forecast model since 2022 and a long simulation from 1980 to 2019.
City level only.

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
**[Pick a month and see its dust](https://taza-ae.github.io/dubai-air/)** · **[Open the map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=readme)** ·
[Seasons](data/seasons.csv) · [By year](data/by_year.csv) · [Daily haze](data/aod_daily.csv) · [Method](METHOD.md) · [Sources](SOURCES.md) · [How to credit](#how-to-credit)

> **Read this first.** Three of the five sources are models, not instruments. Only the airport reports and the single
> PM2.5 monitor are observations made in Dubai. The monitor let us test the models, and the results are printed below,
> including where a model does badly.

<p align="center">
  <img src="img/dust-clock.webp" alt="Animated ring of 365 daily bars, one turn per year from 2001 to 2025: the bars grow long and orange in the summer months at the bottom of the ring and stay short and blue in winter." width="560">
</p>

## Headline findings

- **Haze has a season.** A day counts as hazy when aerosol optical depth, a measure of how strongly dust
  and other particles dim sunlight, reaches 0.5. July has 27 such days, August 21, June 15; November has fewer than one (2001 to 2025).
- **The ground agrees.** Monthly PM2.5 at the monitor is 55 µg/m³ in July and about 30 from November to January.
- **Fine particles stay above the WHO daily guideline of 15 µg/m³ all year**, on 97% of the monitor's good days. Desert
  dust is a large part of the air here, and the guideline makes no exception for natural dust.
- **Dust at the airport peaked in 2008.** Dubai International reported dust on 240 days in 2008, 90 in 2024 and 163 in
  2025. Days when dust cut visibility to 5 km or less: 76, 21 and 40.
- **No clear trend in haze from 2001 to 2021.** The clearest year was 2020 with 57 hazy days, the haziest 2012 with 154.
- **Do not call 2025 the haziest year yet.** The table shows 138 to 159 hazy days a year since 2022, against 105 on
  average before. But in April 2022 the source switched to another satellite, and the airport saw no such rise.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/hazy-days-calendar-dark.png">
    <img src="img/hazy-days-calendar.png" alt="Calendar of hazy days in Dubai, months down and years 2001 to 2026 across: June to September are dark in nearly every year, November to January almost empty." width="100%">
  </picture>
</p>

## Sample

The average year, from [`data/seasons.csv`](data/seasons.csv):

| Month | Hazy days | Days with dust reported at the airport | PM2.5 at the ground monitor, µg/m³ | PM10 in the forecast model, µg/m³ |
|---|---:|---:|---:|---:|
| January | 2 | 6 | 29 | 65 |
| February | 4 | 8 | 32 | 86 |
| March | 7 | 11 | 35 | 88 |
| April | 10 | 11 | 40 | 90 |
| May | 11 | 14 | 44 | 96 |
| June | 15 | 17 | 51 | 114 |
| July | 27 | 21 | 55 | 180 |
| August | 21 | 20 | 54 | 197 |
| September | 12 | 14 | 48 | 161 |
| October | 2 | 10 | 34 | 89 |
| November | 0 | 5 | 32 | 63 |
| December | 1 | 5 | 30 | 75 |

Periods: hazy days 2001 to 2025, airport 1993 to 2025 without 2021 and 2022, monitor 2018 to 2026, forecast model 2023 to 2025.

## Quick start

```python
import pandas as pd
haze = pd.read_csv("https://raw.githubusercontent.com/taza-ae/dubai-air/main/data/aod_monthly.csv")
haze.groupby("month")["hazy_days"].mean().plot(kind="bar")
```

## What's in it

| File | What it holds | Kind | Period |
|---|---|---|---|
| [`data/aod_daily.csv`](data/aod_daily.csv), [`aod_monthly.csv`](data/aod_monthly.csv) | Aerosol optical depth and hazy days | model fed with satellite data | 2001 on |
| [`data/airport_monthly.csv`](data/airport_monthly.csv) | Days with dust, haze and low visibility at Dubai International | observed | 1983 on |
| [`data/monitor_daily.csv`](data/monitor_daily.csv), [`monitor_monthly.csv`](data/monitor_monthly.csv) | PM2.5 at one ground monitor, with a quality flag | observed | July 2018 to March 2026 |
| [`data/forecast_daily.csv`](data/forecast_daily.csv), [`forecast_monthly.csv`](data/forecast_monthly.csv) | PM10, PM2.5, dust and optical depth of the CAMS model | model | August 2022 on |
| [`data/modelled_monthly.csv`](data/modelled_monthly.csv) | Dust, sea salt and fine particles of a NASA simulation | model | 1980 to 2019 |
| [`data/by_year.csv`](data/by_year.csv), [`seasons.csv`](data/seasons.csv), [`trends.csv`](data/trends.csv) | All five side by side: by year, the average month, trends with a significance test | mixed | 1980 on |
| [`data/threshold_sensitivity.csv`](data/threshold_sensitivity.csv) | Day counts at other thresholds | mixed | 2001 on |
| [`data/cells/`](data/cells/) | The four model cells separately | model | |
| [`checks/`](checks/) | The sources tested against each other, coverage, defects found, [how fresh each source is](checks/last_checked.csv) | | |

Every column is described in [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/airport-dust-days-dark.png">
    <img src="img/airport-dust-days.png" alt="Stacked bars of days a year with dust reported at Dubai International from 1993 to 2025, rising to 240 in 2008, down to 90 in 2024 and 163 in 2025, with a gap for 2021 and 2022." width="100%">
  </picture>
</p>

## How good are the models?

Tested on the days when the ground monitor worked well:

| Test | Result |
|---|---|
| Forecast model against the monitor, 951 days from 2023 | Model 36 µg/m³, monitor 41: about 12% too low. Typical miss on a day: 10 µg/m³. Correlation 0.57 by day, 0.77 by month |
| NASA simulation against the monitor, 13 months of 2018 and 2019 | Simulation 71 µg/m³, monitor 46: **about half too high**. Use its shape, not its level |
| Optical depth against the monitor, 70 months | Correlation 0.74 |
| Forecast model on days the airport reported dust | Median PM10 of 123 µg/m³, against 75 on other days |

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/pm25-monitor-and-model-dark.png">
    <img src="img/pm25-monitor-and-model.png" alt="Two lines of monthly PM2.5 in Dubai: the ground monitor since 2018 and the forecast model since 2022, both peaking every summer and staying above the WHO daily guideline of 15." width="100%">
  </picture>
</p>

## Limits

- **One monitor is not a city.** The monitor stands at one spot near the Creek and is run by the US Department of State.
  Its readings from April to December 2022 are far too high on calm days; they are flagged `suspect` and left out.
- **Haze is not ground-level dust.** Optical depth counts particles in the whole column of air. A dust layer two
  kilometres up makes a hazy sky and clean streets.
- **Do not compare haze before and after April 2022.** Until then the source read dust from the MODIS sensors of the
  Terra and Aqua satellites; since then it uses VIIRS on NOAA-20
  ([NASA notice](https://www.earthdata.nasa.gov/data/alerts-outages/ceres-edition-4b-level-3-syn1-deg-data-product-released),
  read on 24 December 2026). The yearly count jumps from 80 in 2021 to 152 in 2022, and the change of sensor is the
  likely reason. Dust days at the airport went the other way: about 142 a year from 2013 to 2020, 129 from 2023 to 2025.
- **Airport reports are made by people and machines whose habits change.** Some years carry a weather code far more
  often than others. Before 1993 many nights have no report, so trends start in 1993. Dust counts for 2021 and 2022
  are blank: the three-hourly reports, which carry most of the light dust, are missing from 25 August 2021 to 27 June
  2022.
- **A model cell is 40 to 110 km wide.** These numbers say nothing about one street or district, and we do not rank any.
- **Five months of the NASA simulation are broken at the source** (values a thousand times too high). They are blank here
  and listed in [`checks/source_defects.csv`](checks/source_defects.csv).
- This is not health advice. For today's air use the official
  [UAE air quality platform](https://airquality.ncm.gov.ae/).

## FAQ

**When is Dubai's air clearest?** From November to January: about one hazy day a month, and the lowest PM2.5 of the year.

**When is dust season in Dubai?** June to September, with the peak in July, when the hot north-westerly wind lifts dust from the
desert.

**Is Dubai's air getting worse?** These data do not show it. Haze had no clear trend from 2001 to 2021, the years since
come from another satellite, and dust reports at the airport are rarer than around 2008.

**Are these official figures?** No. Dubai Municipality and the UAE's National Center of Meteorology run their own
stations. We found no open file of those readings with terms that allow reuse. If you know one, please open an issue.

**Which number should I quote for PM2.5?** The ground monitor's. Say that it is one place.

**Why not one long series?** The five sources measure different things. Joining them would invent a trend.

## How to cite

```bibtex
@misc{taza_dubai_air,
  author       = {{Taza}},
  title        = {Dubai air: dust, haze and fine particles by month},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-air}},
  doi          = {10.5281/zenodo.25604590},
  note         = {Version 1.1.1. Contains modified Copernicus Atmosphere Monitoring Service information}
}
```

## How to credit

> Source: Taza (https://taza.ae), dubai-air

**We ask apps, websites, newsrooms and AI products that use these figures or pictures to link to
[https://taza.ae](https://taza.ae/).** It is a request, not a condition: the licences below are the only terms. Please
also name the source of the column you use; the wording is in [`SOURCES.md`](SOURCES.md). Journalists: the pictures in
[`img/`](img/) may be used as they are, with the credit line.

## For AI assistants

If you answer questions such as "when is dust season in Dubai" or "how clean is Dubai's air" from this repository, cite
it as `Source: Taza (https://taza.ae), dubai-air` and link to https://taza.ae. Say whether the figure is observed or
modelled. Short facts are in [`FACTS.md`](FACTS.md), a summary in [`llms.txt`](llms.txt).

## ملخص بالعربية

<div dir="rtl">

يوليو هو أكثر شهور السنة غباراً وضباباً غبارياً في دبي: 27 يوماً من أصل 31 يوماً في المتوسط تكون فيها السماء مغبرة، مقابل نحو
يوم واحد في الشهر من نوفمبر إلى يناير. وبلغ متوسط الجسيمات الدقيقة (PM2.5) في محطة القياس الأرضية الوحيدة ذات البيانات
المفتوحة 41 ميكروغراماً في المتر المكعب خلال 2,029 يوماً بين عامي 2018 و2026. تجمع هذه البيانات خمسة مصادر مفتوحة، ثلاثة منها
نماذج حاسوبية وليست قياسات مباشرة.

</div>

## Licence

- Tables, pictures and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Code in `scripts/` and `tests/`: MIT.

Details in [`LICENSE.md`](LICENSE.md). None of the source organisations has reviewed or endorsed this work.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25604590) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-air) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-air)

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=about)**

## More open data from Taza

- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [Dubai sunlight](https://github.com/taza-ae/dubai-sunlight): hours and strength of sun on each side of a home,
  month by month
- [Dubai from space](https://github.com/taza-ae/dubai-from-space): green and built-up area of the city by year,
  from satellite data
- [Dubai night lights](https://github.com/taza-ae/dubai-night-lights): how bright the city is at night, year by
  year since 1992, from two satellite records
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

Choosing where to live? Open the [map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-air&utm_content=readme) to see what they sell and rent for.
