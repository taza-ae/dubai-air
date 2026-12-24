#!/usr/bin/env python3
"""Hourly CAMS global forecast values for the four model cells over Dubai.

Source: the open copy of the Copernicus Atmosphere Monitoring Service global atmospheric composition
forecasts kept by Open-Meteo in a public bucket (s3://openmeteo/data/cams_global). No key, no account.
Each file there is one variable for 217 hours of the whole globe on a 0.4 degree grid; only the 2 x 2
block over Dubai is read from each, by byte range, so a full run moves a few megabytes.

    python scripts/fetch_cams.py --out source            # everything, or top up what is there
    python scripts/fetch_cams.py --out source --last 6   # re-read only the six newest files

Writes source/cams_hourly_YYYY.csv.gz, one file a year: time (UTC), cell, pm10, pm2_5, dust (micrograms per cubic metre),
aod (aerosol optical depth at 550 nm).
"""
import argparse
import glob
import gzip
import io
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

BUCKET = "openmeteo/data/cams_global"
VARS = {"pm10": "pm10", "pm2_5": "pm2_5", "dust": "dust", "aerosol_optical_depth": "aod"}
CHUNK_HOURS = 217
GRID_STEP = 0.4
LAT_IDX = (287, 288)      # 24.8N, 25.2N
LON_IDX = (588, 589)      # 55.2E, 55.6E
EPOCH = pd.Timestamp("1970-01-01")


def cell_name(i, j):
    return f"{-90 + i * GRID_STEP:.1f}N_{-180 + j * GRID_STEP:.1f}E"


def read_chunk(fs, var, chunk, tries=5):
    from omfiles import OmFileReader
    path = f"{BUCKET}/{var}/chunk_{chunk}.om"
    for k in range(tries):
        try:
            r = OmFileReader.from_fsspec(fs, path)
            a = np.asarray(r[LAT_IDX[0]:LAT_IDX[1] + 1, LON_IDX[0]:LON_IDX[1] + 1, :], dtype="float32")
            r.close()
            return chunk, a
        except Exception as e:  # network hiccup: wait and try again
            if k == tries - 1:
                raise
            print(f"retry {var} {chunk}: {e}", file=sys.stderr)
            time.sleep(3 * (k + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="source")
    ap.add_argument("--last", type=int, default=0, help="re-read only this many newest files")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    import s3fs
    fs = s3fs.S3FileSystem(anon=True, config_kwargs={"max_pool_connections": 32})
    have = sorted(glob.glob(os.path.join(a.out, "cams_hourly_*.csv.gz")))
    old = pd.concat([pd.read_csv(p, parse_dates=["time"]) for p in have]) if have else None
    frames = {}
    for var, col in VARS.items():
        names = [p.split("/")[-1] for p in fs.ls(f"{BUCKET}/{var}")]
        chunks = sorted(int(re.findall(r"\d+", n)[0]) for n in names if n.startswith("chunk_"))
        if a.last and old is not None:
            chunks = chunks[-a.last:]
        with ThreadPoolExecutor(a.workers) as ex:
            got = sorted(ex.map(lambda c: read_chunk(fs, var, c), chunks))
        rows = []
        for chunk, arr in got:
            t = pd.date_range(EPOCH + pd.Timedelta(hours=chunk * CHUNK_HOURS), periods=arr.shape[2], freq="h")
            for i in range(arr.shape[0]):
                for j in range(arr.shape[1]):
                    rows.append(pd.DataFrame({"time": t, "cell": cell_name(LAT_IDX[0] + i, LON_IDX[0] + j),
                                              col: arr[i, j, :]}))
        frames[col] = pd.concat(rows).dropna()
        print(var, len(chunks), "files", len(frames[col]), "values", file=sys.stderr)
    new = None
    for col, f in frames.items():
        new = f if new is None else new.merge(f, on=["time", "cell"], how="outer")
    if old is not None:
        # a newer value wins; an hour that one variable is missing in the new files keeps its old value
        new = new.set_index(["time", "cell"]).combine_first(old.set_index(["time", "cell"])).reset_index()
        new = new[["time", "cell"] + list(VARS.values())]
    new = new[new["time"] < pd.Timestamp.now(tz="UTC").tz_localize(None).floor("D")]   # no forecast hours
    new = new.sort_values(["time", "cell"])
    for col, digits in (("pm10", 1), ("pm2_5", 1), ("dust", 1), ("aod", 3)):
        new[col] = new[col].round(digits)
    for year, part in new.groupby(new["time"].dt.year):
        path = os.path.join(a.out, f"cams_hourly_{year}.csv.gz")
        buf = io.StringIO()
        part.to_csv(buf, index=False, date_format="%Y-%m-%dT%H:%M")
        data = buf.getvalue().encode()
        if os.path.exists(path) and gzip.open(path, "rb").read() == data:
            continue
        with open(path, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0) as gz:
            gz.write(data)
        print("wrote", path, len(part), "rows", file=sys.stderr)
    print("hours from", new["time"].min(), "to", new["time"].max(), file=sys.stderr)


if __name__ == "__main__":
    main()
