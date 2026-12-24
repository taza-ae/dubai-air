#!/usr/bin/env python3
"""Draw the charts and the dust clock from the tables in data/.

    python scripts/figures.py --out . [--fonts folder] [--mp4 folder --ffmpeg path]

--fonts: a folder with Geist-Regular.ttf, Geist-Medium.ttf and Geist-Bold.ttf (SIL Open Font Licence); without it the
charts use DejaVu Sans. --mp4 also writes a square and a wide video of the dust clock for posts.
"""
import argparse
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "light": dict(surface="#ffffff", text="#191919", text2="#666666", grid="#e6e6e6", s1="#257de0", s2="#f47230",
                  empty="#f1f1f1", ramp=["#f6efe2", "#ecd3a0", "#dca557", "#b86f25", "#7a3d12", "#3f1c08"]),
    "dark": dict(surface="#191919", text="#efefef", text2="#9c9c9c", grid="#333333", s1="#338ced", s2="#e76624",
                 empty="#232323", ramp=["#2a2622", "#5a4326", "#94652a", "#c98d3c", "#ecc27a", "#fff0cf"]),
}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CREDIT = "Source: Taza (https://taza.ae), dubai-air"


def use_fonts(folder):
    plt.rcParams["font.family"] = ["DejaVu Sans"]
    if folder:
        for f in glob.glob(os.path.join(folder, "Geist-*.ttf")):
            font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = ["Geist", "DejaVu Sans"]


def font(size, bold=False):
    p = font_manager.findfont(font_manager.FontProperties(family=plt.rcParams["font.family"][0],
                                                          weight="bold" if bold else "normal"))
    return ImageFont.truetype(p, size)


def style(ax, t, grid=True):
    ax.set_facecolor(t["surface"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(t["grid"])
    ax.tick_params(colors=t["text2"], length=0, labelsize=11)
    if grid:
        ax.yaxis.grid(True, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


def finish(fig, t, title, subtitle, note, path):
    fig.text(0.06, 0.955, title, color=t["text"], fontsize=18, fontweight="bold", ha="left", va="top")
    fig.text(0.06, 0.893, subtitle, color=t["text2"], fontsize=11.5, ha="left", va="top")
    fig.text(0.06, 0.05, note, color=t["text2"], fontsize=9.5, ha="left", va="bottom", linespacing=1.35)
    fig.text(0.06, 0.02, CREDIT, color=t["text2"], fontsize=9.5, ha="left", va="bottom")
    fig.savefig(path, dpi=160, facecolor=t["surface"])
    plt.close(fig)


def chart_calendar(data, path, t):
    """Hazy days in every month since 2001: years across, months down."""
    m = pd.read_csv(f"{data}/aod_monthly.csv")
    m = m[m["days"] == m["days_in_month"]]
    g = m.pivot(index="month", columns="year", values="hazy_days").reindex(range(1, 13))
    cmap = LinearSegmentedColormap.from_list("dust", t["ramp"])
    fig = plt.figure(figsize=(10, 6.2))
    ax = fig.add_axes([0.095, 0.17, 0.875, 0.62])
    style(ax, t, grid=False)
    ax.spines["bottom"].set_visible(False)
    years = list(g.columns)
    for i, y in enumerate(years):
        for mo in range(1, 13):
            v = g.loc[mo, y]
            ax.add_patch(plt.Rectangle((i + 0.04, mo - 1 + 0.05), 0.92, 0.90, lw=0,
                                       facecolor=t["empty"] if np.isnan(v) else cmap(v / 31.0)))
            if not np.isnan(v) and v >= 25:
                r, gr, b, _ = cmap(v / 31.0)
                ax.text(i + 0.5, mo - 0.5, "%d" % v, ha="center", va="center", fontsize=8.5,
                        color="#ffffff" if 0.3 * r + 0.59 * gr + 0.11 * b < 0.55 else "#191919")
    ax.set_xlim(0, len(years))
    ax.set_ylim(12, 0)
    ax.set_yticks(np.arange(12) + 0.5)
    ax.set_yticklabels(MONTHS)
    ax.set_xticks([i + 0.5 for i, y in enumerate(years) if y % 5 == 0 or i == 0])
    ax.set_xticklabels([y for i, y in enumerate(years) if y % 5 == 0 or i == 0])
    c = years.index(2022)      # April 2022, MODIS gives way to VIIRS: the line steps from March to April of that column
    ax.plot([c + 1, c + 1, c, c], [-0.1, 3, 3, 12.1], color=t["text"], lw=1.5, ls=(0, (6, 3)), clip_on=False)
    ax.text(c + 0.9, -0.15, "new satellite", ha="right", va="bottom", fontsize=9.5, color=t["text"])
    ky, kx = 0.853, 0.70           # key: one ramp, 0 to 31 days
    k = fig.add_axes([kx, ky, 0.20, 0.018])
    k.imshow(np.linspace(0, 1, 200)[None, :], aspect="auto", cmap=cmap)
    k.axis("off")
    fig.text(kx - 0.008, ky + 0.009, "0", color=t["text2"], fontsize=10, ha="right", va="center")
    fig.text(kx + 0.208, ky + 0.009, "31 days", color=t["text2"], fontsize=10, ha="left", va="center")
    finish(fig, t, "Dubai's haze has a season, and it is July",
           "Days a month with aerosol optical depth of 0.5 or more; numbers where 25 or more",
           "NASA CERES SYN1deg through NASA POWER, a model fed with satellite data. From April 2022 the satellite is another one: "
           "do not compare\nyears across the dashed line.", path)


def chart_airport(data, path, t):
    y = pd.read_csv(f"{data}/by_year.csv").dropna(subset=["airport_dust_days"])
    y = y[y["year"] >= 1993]
    low = y["airport_dust_low_visibility_days"].astype(float).values
    rest = y["airport_dust_days"].astype(float).values - low
    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.07, 0.17, 0.90, 0.58])
    style(ax, t)
    ax.bar(y["year"], low, 0.74, color=t["s2"], edgecolor=t["surface"], linewidth=1.4, label="Dust with visibility of 5 km or less")
    ax.bar(y["year"], rest, 0.74, bottom=low, color=t["s1"], edgecolor=t["surface"], linewidth=1.4, label="Dust, visibility above 5 km")
    tot = low + rest
    gap = sorted(set(range(int(y["year"].min()), int(y["year"].max()))) - set(y["year"]))
    if gap:                                    # years with reports missing: a named gap, not a low bar
        ax.axvspan(gap[0] - 0.45, gap[-1] + 0.45, color=t["empty"], zorder=0)
        ax.text((gap[0] + gap[-1]) / 2.0, 6, "reports\nmissing", ha="center", va="bottom", fontsize=9.5, color=t["text2"])
    for i in sorted({int(np.argmax(tot)), len(tot) - 2, len(tot) - 1}):
        ax.text(y["year"].values[i], tot[i] + 4, "%d" % tot[i], ha="center", va="bottom", color=t["text"], fontsize=11)
    ax.set_xlim(y["year"].min() - 0.7, y["year"].max() + 0.7)
    ax.set_ylim(0, 275)
    ax.set_ylabel("days a year", color=t["text2"], fontsize=10.5)
    leg = ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=2, frameon=False, fontsize=10.5, handlelength=1.0)
    for x in leg.get_texts():
        x.set_color(t["text"])
    finish(fig, t, "Dust days at the airport peaked in 2008",
           "Days a year when Dubai International reported dust in the air at least once",
           "Counted from the airport's weather reports in NOAA GHCNh. Reporting habits changed over the years.", path)


def chart_monitor(data, path, t):
    m = pd.read_csv(f"{data}/monitor_monthly.csv")
    f = pd.read_csv(f"{data}/forecast_monthly.csv")
    m, f = m[m["days"] >= 20].copy(), f[f["days"] >= 28].copy()
    for d in (m, f):
        d["t"] = d["year"] + (d["month"] - 0.5) / 12
    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.07, 0.17, 0.90, 0.60])
    style(ax, t)
    def broken(d, col):          # a gap in the months is a gap in the line
        idx = d["year"] * 12 + d["month"]
        s = pd.Series(d[col].values, index=idx.values).reindex(range(idx.min(), idx.max() + 1))
        return (s.index.values - 0.5) / 12.0, s.values
    ax.axvspan(2022.25, 2023.0, color=t["empty"], zorder=0)
    ax.text(2022.625, 81, "monitor faulty,\nleft out", ha="center", va="top", fontsize=9.5, color=t["text2"])
    x, v = broken(m, "pm25_mean")
    ax.plot(x, v, color=t["s1"], lw=2.2, marker="o", ms=4.5, mec=t["surface"], mew=0.8, label="Ground monitor")
    x, v = broken(f, "pm2_5_mean")
    ax.plot(x, v, color=t["s2"], lw=2.2, label="CAMS forecast model")
    ax.axhline(15, color=t["text2"], lw=1.2, ls=(0, (4, 3)))
    ax.text(2018.35, 13.6, "WHO daily guideline, 15", color=t["text2"], fontsize=10, va="top")
    ax.set_xlim(2018.3, 2027.05)
    ax.set_ylim(0, 84)
    ax.set_xticks(range(2019, 2028))
    ax.set_ylabel("µg/m³ of PM2.5", color=t["text2"], fontsize=10.5)
    leg = ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=2, frameon=False, fontsize=10.5, handlelength=1.4)
    for x_ in leg.get_texts():
        x_.set_color(t["text"])
    finish(fig, t, "Fine particles stay above the guideline all year",
           "Monthly mean PM2.5: one ground monitor in Dubai against the forecast model over the city",
           "Monitor: US Department of State through OpenAQ. Model: Copernicus Atmosphere Monitoring Service through Open-Meteo.", path)


def dust_clock(data, out, mp4=None, ffmpeg="ffmpeg", title=None):
    """A year as a ring: 365 daily bars, January at the top, clockwise; one turn of the loop per year of data."""
    d = pd.read_csv(f"{data}/aod_daily.csv", parse_dates=["date"])
    d["doy"] = d["date"].dt.dayofyear.clip(upper=365)
    g = d.groupby([d["date"].dt.year, "doy"])["aod"].mean().unstack()
    g = g[g.notna().sum(axis=1) >= 360].interpolate(axis=1, limit_direction="both")
    hazy = d.assign(y=d["date"].dt.year, h=d["aod"] >= 0.5).groupby("y")["h"].sum()
    years = list(g.index)
    k = np.ones(5) / 5.0                       # five-day mean, wrapped round the year end
    vals = np.array([np.convolve(np.r_[v[-2:], v, v[:2]], k, "valid") for v in g.values])
    cmap = LinearSegmentedColormap.from_list("dust", ["#3b5a78", "#7f8b86", "#d8ae62", "#e07f2a", "#b23a12"])
    S, SS = 800, 2
    cx, cy, r0, rs = S * SS / 2.0, S * SS / 2.0, 150 * SS, 175 * SS
    a0 = np.radians(np.arange(365) / 365.0 * 360 - 90)
    a1 = np.radians((np.arange(365) + 0.80) / 365.0 * 360 - 90)
    F = {"y": font(76 * SS, True), "h": font(21 * SS), "m": font(20 * SS), "s": font(14 * SS), "w": font(21 * SS, True)}

    def frame(v, year, days):
        im = Image.new("RGB", (S * SS, (S + 64) * SS), "#0b1826")
        q = ImageDraw.Draw(im)
        for lev in (0.5, 1.0):
            rr = r0 + rs * lev / 1.25
            q.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline="#22364a", width=SS)
        for i in range(365):
            x = min(v[i], 1.25) / 1.25
            r1 = r0 + rs * x
            col = tuple(int(255 * c) for c in cmap(min(v[i] / 1.1, 1.0))[:3])
            q.polygon([(cx + r0 * np.cos(a0[i]), cy + r0 * np.sin(a0[i])), (cx + r1 * np.cos(a0[i]), cy + r1 * np.sin(a0[i])),
                       (cx + r1 * np.cos(a1[i]), cy + r1 * np.sin(a1[i])), (cx + r0 * np.cos(a1[i]), cy + r0 * np.sin(a1[i]))], fill=col)
        for mo in range(12):
            an = np.radians((mo + 0.5) * 30 - 90)
            q.text((cx + (r0 + rs + 26 * SS) * np.cos(an), cy + (r0 + rs + 26 * SS) * np.sin(an)), MONTHS[mo], font=F["m"],
                   fill="#a9b8c6", anchor="mm")
        q.text((cx, cy - 22 * SS), str(year), font=F["y"], fill="#ffffff", anchor="mm")
        q.text((cx, cy + 40 * SS), "%d hazy days" % days, font=F["h"], fill="#e8c27a", anchor="mm")
        q.text((24 * SS, (S + 26) * SS), "Haze over Dubai, day by day. Rings: optical depth 0.5 and 1.0", font=F["s"], fill="#a9b8c6", anchor="lm")
        q.text((24 * SS, (S + 47) * SS), "NASA CERES SYN1deg, five-day mean" + (". Another satellite since April 2022" if year >= 2022 else ""), font=F["s"], fill="#71859a", anchor="lm")
        q.text(((S - 24) * SS, (S + 36) * SS), "taza.ae", font=F["w"], fill="#ffffff", anchor="rm")
        return im.resize((S, S + 64), Image.LANCZOS)

    seq, dur = [], []
    n = len(years)
    for i, y in enumerate(years):
        seq.append(frame(vals[i], y, hazy[y]))
        dur.append(620)
        nxt = vals[(i + 1) % n]
        for w in (0.25, 0.5, 0.75):                 # the last year eases back into the first: a seamless loop
            seq.append(frame(vals[i] * (1 - w) + nxt * w, y if w <= 0.5 else years[(i + 1) % n],
                             hazy[y] if w <= 0.5 else hazy[years[(i + 1) % n]]))
            dur.append(60)
    seq[0].save(f"{out}/img/dust-clock.webp", save_all=True, append_images=seq[1:], duration=dur, loop=0, quality=70, method=4)
    keep = [i for i in range(len(seq)) if i % 4 in (0, 2)]
    pal = [seq[i].resize((520, 562), Image.LANCZOS).quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE) for i in keep]
    pal[0].save(f"{out}/img/dust-clock.gif", save_all=True, append_images=pal[1:],
                duration=[620 if i % 4 == 0 else 120 for i in keep], loop=0, optimize=True)
    if mp4:
        video(seq, dur, mp4, ffmpeg, title)


def video(seq, dur, folder, ffmpeg, title=None, fps=30):
    import subprocess
    os.makedirs(folder, exist_ok=True)
    for name, (vw, vh) in (("dust-clock-square.mp4", (1080, 1080)), ("dust-clock-wide.mp4", (1280, 720))):
        p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{vw}x{vh}",
                              "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                              "-movflags", "+faststart", os.path.join(folder, name)], stdin=subprocess.PIPE)
        if title:                                   # a still opening card, then a short blend into the first year
            t = Image.open(title).convert("RGB")
            k = min(vw / float(t.width), vh / float(t.height))
            t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
            card = Image.new("RGB", (vw, vh), "#0b1826")
            card.paste(t, ((vw - t.width) // 2, (vh - t.height) // 2))
            cards = [card] * int(1.6 * fps)
        for i, (im, ms) in enumerate(zip(seq, dur)):
            k = min(vw / im.width, vh / im.height)
            r = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
            c = Image.new("RGB", (vw, vh), "#0b1826")
            c.paste(r, ((vw - r.width) // 2, (vh - r.height) // 2))
            if i == 0 and title:
                for x in cards + [Image.blend(card, c, q / 12.0) for q in range(1, 12)]:
                    p.stdin.write(x.tobytes())
            data = c.tobytes()
            for _ in range(max(1, round(ms * fps / 1000))):
                p.stdin.write(data)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed on " + name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    ap.add_argument("--fonts")
    ap.add_argument("--mp4")
    ap.add_argument("--title", help="picture for the opening card of the videos")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--charts-only", action="store_true")
    a = ap.parse_args()
    use_fonts(a.fonts)
    data = os.path.join(a.out, "data")
    os.makedirs(os.path.join(a.out, "img"), exist_ok=True)
    for mode, t in THEMES.items():
        x = "" if mode == "light" else "-dark"
        chart_calendar(data, f"{a.out}/img/hazy-days-calendar{x}.png", t)
        chart_airport(data, f"{a.out}/img/airport-dust-days{x}.png", t)
        chart_monitor(data, f"{a.out}/img/pm25-monitor-and-model{x}.png", t)
    if not a.charts_only:
        dust_clock(data, a.out, a.mp4, a.ffmpeg, a.title)
    return 0


if __name__ == "__main__":
    sys.exit(main())
