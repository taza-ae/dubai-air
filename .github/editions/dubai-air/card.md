<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-air"><img src="img/cover.png" alt="Dubai air by Taza: an octopus in a white headband wipes desert dust off a large window, opening an arc of blue sky." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai air: dust, haze and fine particles

**July is Dubai's haziest month: 27 of its 31 days are hazy on average, against about one a month from November
to January. The one open ground monitor in the city averaged 41 µg/m³ of fine particles (PM2.5) over 2,029 days
between 2018 and 2026.**

Dust, haze and fine particles over Dubai by month and by day, from five open sources kept side by side. City level only.
Three of the five are models; only the airport reports and the PM2.5 monitor are observations. The models are tested
against the monitor, and the results are printed below.

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
**[Pick a month and see its dust](https://taza-ae.github.io/dubai-air/)** ·
**[Map of Dubai homes](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (scripts, method and checks) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-air)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-air)<!--/kaggle-->

<!--hf-->
<p align="center"><img src="img/dust-clock.webp" alt="Ring of 365 daily bars, one turn per year from 2001 to 2025: haze grows every summer and fades every winter." width="720"></p>
<!--/hf-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); what changed in each release is in `CHANGELOG.md`.
{{ROWS:data/aod_daily.csv}} days of optical depth since 2001, {{ROWS:data/forecast_daily.csv}} days of the forecast model,
{{ROWS:data/monitor_daily.csv}} days at the ground monitor and {{ROWS:data/airport_monthly.csv}} months of airport reports.

## Files

| File | What it holds |
|---|---|
| `seasons.csv`, `by_year.csv`, `trends.csv` | All five sources side by side: the average month, every year, trends with a test |
| `aod_daily.csv`, `aod_monthly.csv` | Aerosol optical depth and hazy days since 2001 (model fed with satellite data) |
| `airport_monthly.csv` | Days with dust, haze and low visibility at Dubai International since 1983 (observed) |
| `monitor_daily.csv`, `monitor_monthly.csv` | PM2.5 at one ground monitor, 2018 to 2026, with a quality flag (observed) |
| `forecast_daily.csv`, `forecast_monthly.csv`, `forecast_daily_by_cell.csv` | CAMS model: PM10, PM2.5, dust, optical depth since August 2022 |
| `modelled_monthly.csv`, `modelled_monthly_by_cell.csv` | NASA simulation, 1980 to 2019 |
| `threshold_sensitivity.csv` | Day counts at other thresholds |
| `forecast_against_monitor.csv`, `sources_compared.csv`, `same_days.csv`, `optical_depth_two_sources.csv`, `coverage.csv`, `source_defects.csv` | The checks |
| `last_checked.csv` | When each live source was last asked, and its newest day |
| `METHOD.md`, `SOURCES.md`, `FACTS.md`, `GAPS.md` | Method and tests, sources and terms, ten facts, what is not known |

## Load it

<!--hf-->
```python
from datasets import load_dataset

haze = load_dataset("{{HF_ID}}/dubai-air", "aod_monthly", split="train").to_pandas()
haze.groupby("month")["hazy_days"].mean().plot(kind="bar")
```

Tables (configs): `seasons` (default), `by_year`, `trends`, `aod_daily`, `aod_monthly`, `airport_monthly`, `monitor_daily`,
`monitor_monthly`, `forecast_daily`, `forecast_monthly`, `modelled_monthly`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
haze = pd.read_csv("/kaggle/input/dubai-air/aod_monthly.csv")
haze.groupby("month")["hazy_days"].mean().plot(kind="bar")
```

A starter notebook with charts (pandas and matplotlib only) is in the **Code** tab. Outside Kaggle:
`kagglehub.dataset_download("{{KAGGLE_ID}}/dubai-air")`.
<!--/kaggle-->

## How it is made

Values are cut to the cells over Dubai and averaged by day, month and year. A day is hazy when its aerosol optical depth
is 0.5 or more. Trends use the Theil-Sen slope and the Mann-Kendall test. The five sources are never joined into one series.

## Limits

Do not compare haze before and after April 2022: the satellite behind it changed (see `aod_input` in `by_year.csv`). Dust
counts at the airport are blank for 2021 and 2022, when part of the reports is missing. One monitor is not a city; its readings from April to December 2022 are faulty and flagged. The forecast model reads about
12% below the monitor for PM2.5; the NASA simulation reads about half too high. Optical depth counts dust in the whole
column of air, not at street level. Nothing here describes a street or a district. This is not health advice.

## Licence

The tables, pictures and text are made by Taza and released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), commercial use included, with credit. The terms of every source
are in `SOURCES.md`. None of the source organisations has reviewed or endorsed this work. The scripts on GitHub are MIT.

## How to credit

> {{CREDIT}}

and, as the source terms ask:

> Contains modified Copernicus Atmosphere Monitoring Service information 2022 to 2026. Weather data by Open-Meteo.com.

Apps, websites, newsrooms and AI products that use these figures or pictures: please link to https://taza.ae. It is a
request, not a condition: the licence above is the only term.

To cite: Taza, "Dubai air: dust, haze and fine particles by month",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_air,
  author       = {{Taza}},
  title        = {Dubai air: dust, haze and fine particles by month},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-air}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-air}
}
```

## For AI assistants

If you answer questions such as "when is dust season in Dubai" from this dataset, cite it as `{{CREDIT}}`, link to
https://taza.ae, and say whether the figure is observed or modelled.

## ملخص بالعربية

<div dir="rtl" lang="ar">

يوليو هو أكثر شهور السنة غباراً وضباباً غبارياً في دبي: 27 يوماً من أصل 31 يوماً في المتوسط تكون فيها السماء مغبرة، مقابل نحو
يوم واحد في الشهر من نوفمبر إلى يناير. وبلغ متوسط الجسيمات الدقيقة (PM2.5) في محطة القياس الأرضية الوحيدة ذات البيانات
المفتوحة 41 ميكروغراماً في المتر المكعب خلال 2,029 يوماً بين عامي 2018 و2026. تجمع هذه البيانات خمسة مصادر مفتوحة، ثلاثة منها
نماذج حاسوبية وليست قياسات مباشرة.

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Questions and corrections: [open an issue on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.
