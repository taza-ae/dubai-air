# %% [markdown]
# # Dubai air: starter notebook
#
# Dust, haze and fine particles over Dubai, made by [Taza](https://taza.ae/). This notebook draws the haze season, the
# years, the ground monitor against the forecast model, and dust days at the airport.
#
# GitHub: [taza-ae/dubai-air](https://github.com/taza-ae/dubai-air) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-air/v1.1.0/"
CREDIT = "Source: Taza (https://taza.ae), dubai-air"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.figsize": (11, 5)})


def path(name, folder="data/"):
    """Find a file of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RELEASE + folder + name


def done(fig, title, ylabel=None):
    ax = fig.axes[0]
    ax.set_title(title, loc="left", fontweight="bold")
    if ylabel:
        ax.set_ylabel(ylabel)
    fig.text(0.01, 0.005, CREDIT, fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    plt.show()


# %% [markdown]
# ## The haze season
#
# A day is hazy when its aerosol optical depth is 0.5 or more. This source is a model fed with satellite data. In April 2022
# its satellite changed, so years before and after the blue line are not comparable.

# %%
s = pd.read_csv(path("seasons.csv"))
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, ax = plt.subplots()
ax.bar(names, s.aod_hazy_days, color="#dca557")
ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
done(fig, "Hazy days in the average month, 2001 to 2025", "days")

# %%
a = pd.read_csv(path("aod_monthly.csv"))
a = a[a.days == a.days_in_month]
g = a.pivot(index="month", columns="year", values="hazy_days")
fig, ax = plt.subplots(figsize=(12, 5))
im = ax.imshow(g, cmap="YlOrBr", aspect="auto", vmin=0, vmax=31)
ax.set_yticks(range(12), names)
ax.set_xticks(range(0, g.shape[1], 3), g.columns[::3])
new = list(g.columns).index(2022) + 0.25  # April 2022: another satellite, do not compare across the line
ax.axvline(new - 0.5, color="#257de0", lw=2)
fig.colorbar(im, label="hazy days")
done(fig, "Hazy days by month and year")

# %% [markdown]
# ## Ground monitor against the forecast model
#
# Only good days of the monitor count: April to December 2022 is faulty and flagged.

# %%
m = pd.read_csv(path("monitor_daily.csv"), parse_dates=["date"])
f = pd.read_csv(path("forecast_daily.csv"), parse_dates=["date"])
j = m[m.flag == "ok"].merge(f, on="date")
print(f"{len(j)} days: monitor {j.pm25.mean():.1f}, model {j.pm2_5.mean():.1f} µg/m³, correlation {j.pm25.corr(j.pm2_5):.2f}")
fig, ax = plt.subplots(figsize=(6.5, 6.5))
ax.scatter(j.pm25, j.pm2_5, s=12, alpha=0.4, color="#257de0")
ax.plot([0, 150], [0, 150], color="#999999", lw=1)
ax.set(xlim=(0, 150), ylim=(0, 150), xlabel="ground monitor, µg/m³")
done(fig, "PM2.5 on the same days", "forecast model, µg/m³")

# %% [markdown]
# ## Dust days at the airport
#
# 2021 and 2022 are blank: the three-hourly reports that carry light dust are missing for ten months.

# %%
y = pd.read_csv(path("by_year.csv")).dropna(subset=["airport_dust_days"]).query("year >= 1993")
fig, ax = plt.subplots()
ax.bar(y.year, y.airport_dust_days, color="#257de0", label="dust reported at least once")
ax.bar(y.year, y.airport_dust_low_visibility_days, color="#f47230", label="with visibility of 5 km or less")
ax.legend(frameon=False)
done(fig, "Dust days at Dubai International", "days a year")

# %% [markdown]
# Columns that start with `airport_` and `monitor_` are observed; `aod_`, `forecast_` and `modelled_` are modelled.
# Method and tests: `METHOD.md` in this dataset.
