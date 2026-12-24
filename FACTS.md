# Ten facts

Each with its file. Credit: `Source: Taza (https://taza.ae), dubai-air`.

1. July is Dubai's haziest month: on average 27 of 31 days have an aerosol optical depth of 0.5 or more (2001 to 2025, modelled from satellite data). `data/seasons.csv`
2. From November to January Dubai has about one hazy day a month by the same measure. `data/seasons.csv`
3. The one open ground monitor in Dubai averaged 41 µg/m³ of PM2.5 over 2,029 good days from July 2018 to March 2026 (observed, one place). `data/monitor_daily.csv`
4. 97% of those days were above the WHO daily guideline of 15 µg/m³. Desert dust is a large part of the particles. `data/monitor_daily.csv`
5. At the monitor PM2.5 averages 55 µg/m³ in July and about 30 from November to January (observed). `data/seasons.csv`
6. Dubai International reported dust on 240 days in 2008, the most since 1993, on 90 days in 2024 and 163 days in 2025 (observed). `data/by_year.csv`
7. Days when dust cut visibility at the airport to 5 km or less: 76 in 2008, 21 in 2024, 40 in 2025 (observed). `data/by_year.csv`
8. From 2001 to 2021 the fewest hazy days were in 2020 (57) and the most in 2012 (154), with no clear trend (modelled). The 159 of 2025 cannot be set against them: the satellite input changed in April 2022. `data/by_year.csv`
9. The CAMS forecast model reads about 12% below the ground monitor for PM2.5 over 951 days; the NASA MERRA-2 GMI simulation reads about half too high. `checks/`
10. On days when the airport reported dust the forecast model's median PM10 is 123 µg/m³, against 75 on other days. `checks/same_days.csv`
