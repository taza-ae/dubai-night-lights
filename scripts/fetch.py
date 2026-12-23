#!/usr/bin/env python3
"""Cut the Dubai window out of the open night-light rasters and keep it in a small cache.

Nothing global is stored. The two cloud-optimised sources are read as windows over HTTP; the WorldPop
country file (about 17 MB a year) is downloaded, cut and removed.

    python scripts/fetch.py --cache cache

Sources (terms in SOURCES.md):
  viirs_olm   Annual VIIRS night lights (EOG VNL V2, masked average radiance), 2012 onwards, the
              OpenLandMap cloud-optimised copy on Zenodo. Integers: radiance times 10 to 2021,
              whole radiance units after (scripts/build.py checks this against WorldPop).
  viirs_wp    The same product family, 2015-2023, WorldPop's UAE cut at 3 arc-seconds with flares
              filtered. Land only.
  harmonized  Li, Zhou, Zhao and Zhao: harmonised DMSP and VIIRS lights, 1992-2024, digital numbers
              0-63, 30 arc-seconds (figshare).
  grid        The 1 km grid and built-up surface of taza-ae/dubai-from-space.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import rasterio
from rasterio.windows import from_bounds

# West, south, east, north. A little wider than the 1 km grid of dubai-from-space.
BOX = (54.70, 24.55, 55.80, 25.55)

OLM = ("https://zenodo.org/api/records/17294744/files/nightlights.average_viirs.v21_m_500m_s_"
       "{y}0101_{y}1231_go_epsg4326_v20250904.tif/content")
OLM_FIRST = 2012          # earlier years in that record are extrapolated, not observed
WORLDPOP = ("https://data.worldpop.org/GIS/Covariates/Global_2015_2030/ARE/VIIRS/v1/fvf/"
            "are_viirs_fvf_{y}_100m_v1.tif")
WORLDPOP_FIRST = 2015
FIGSHARE_ARTICLE = "https://api.figshare.com/v2/articles/9828827"
FROM_SPACE = "https://raw.githubusercontent.com/taza-ae/dubai-from-space/main/"
GRID_FILES = ["data/grid/cells.csv", "data/grid/built_ha_by_epoch.csv", "data/built_by_epoch.csv"]

UA = {"User-Agent": "dubai-night-lights build script"}


def http(url, tries=4, timeout=180):
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            last = e
        except Exception as e:
            last = e
        time.sleep(5 + 10 * k)
    raise RuntimeError("%s: %s" % (url, last))


def write_window(path, data, transform, nodata=None):
    """Save one band as a small GeoTIFF in WGS 84."""
    profile = dict(driver="GTiff", height=data.shape[0], width=data.shape[1], count=1, dtype=str(data.dtype),
                   crs="EPSG:4326", transform=transform, compress="deflate")
    if nodata is not None:
        profile["nodata"] = nodata
    tmp = path + ".part"
    with rasterio.open(tmp, "w", **profile) as dst:
        dst.write(data, 1)
    os.replace(tmp, path)


def cut(src_path, out_path):
    with rasterio.open(src_path) as ds:
        win = from_bounds(*BOX, transform=ds.transform).round_offsets().round_lengths()
        data = ds.read(1, window=win)
        write_window(out_path, data, ds.window_transform(win), ds.nodata)
    return data.shape


def fetch_olm(cache, log):
    for y in range(OLM_FIRST, datetime.date.today().year + 1):
        out = os.path.join(cache, "viirs_olm_%d.tif" % y)
        if not os.path.exists(out):
            try:
                cut("/vsicurl/" + OLM.format(y=y), out)
            except rasterio.errors.RasterioIOError:
                if y <= 2024:
                    raise
                break  # the record has no file for this year yet
            print("viirs_olm", y, flush=True)
            time.sleep(1)
        log["viirs_olm"][str(y)] = OLM.format(y=y)


def fetch_worldpop(cache, log):
    this_year = datetime.date.today().year
    for y in range(WORLDPOP_FIRST, this_year + 1):
        out = os.path.join(cache, "viirs_wp_%d.tif" % y)
        url = WORLDPOP.format(y=y)
        if not os.path.exists(out):
            try:
                blob = http(url)
            except urllib.error.HTTPError:
                break  # the first year WorldPop has not published ends the series
            raw = os.path.join(cache, "worldpop_raw.tif")
            with open(raw, "wb") as f:
                f.write(blob)
            cut(raw, out)
            os.remove(raw)
            print("viirs_wp", y, flush=True)
            time.sleep(2)  # the server refuses bursts
        log["viirs_wp"][str(y)] = url


def fetch_harmonized(cache, log):
    art = json.loads(http(FIGSHARE_ARTICLE))
    log["harmonized_version"] = art.get("version")
    log["harmonized_doi"] = art.get("doi")
    log["harmonized_published"] = art.get("published_date")
    for f in art["files"]:
        if f["name"] == "DN_NTL_2013_simVIIRS.tif":
            # VIIRS of 2013 on the DMSP scale: the same year seen by both sensors, used to test the join
            out = os.path.join(cache, "harmonized_2013_simVIIRS.tif")
            if not os.path.exists(out):
                cut("/vsicurl/" + f["download_url"], out)
            log["harmonized_2013_simVIIRS"] = {"file": f["name"], "url": f["download_url"]}
            continue
        m = re.match(r"Harmonized_DN_NTL_(\d{4})_(calDMSP|simVIIRS)\.tif$", f["name"])
        if not m:
            continue
        y, kind = int(m.group(1)), m.group(2)
        out = os.path.join(cache, "harmonized_%d.tif" % y)
        if not os.path.exists(out):
            cut("/vsicurl/" + f["download_url"], out)
            print("harmonized", y, kind, flush=True)
        log["harmonized"][str(y)] = {"kind": kind, "file": f["name"], "url": f["download_url"]}


def fetch_grid(cache, from_space, log):
    for rel in GRID_FILES:
        out = os.path.join(cache, "from_space_" + os.path.basename(rel))
        if from_space:
            with open(os.path.join(from_space, rel), "rb") as f:
                blob = f.read()
        else:
            blob = http(FROM_SPACE + rel)
        with open(out, "wb") as f:
            f.write(blob)
        log["grid"][rel] = FROM_SPACE + rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--from-space", default=None,
                    help="a local checkout of taza-ae/dubai-from-space, read in place of its GitHub copy")
    args = ap.parse_args()
    os.makedirs(args.cache, exist_ok=True)
    log = {"box": BOX, "viirs_olm": {}, "viirs_wp": {}, "harmonized": {}, "grid": {}}
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4",
                      GDAL_HTTP_RETRY_DELAY="5"):
        fetch_olm(args.cache, log)
        fetch_harmonized(args.cache, log)
    fetch_worldpop(args.cache, log)
    fetch_grid(args.cache, args.from_space, log)
    with open(os.path.join(args.cache, "sources.json"), "w") as f:
        json.dump(log, f, indent=1, sort_keys=True)
    print("done:", len(log["viirs_olm"]), "OpenLandMap years,", len(log["viirs_wp"]), "WorldPop years,",
          len(log["harmonized"]), "harmonised years")
    return 0


if __name__ == "__main__":
    sys.exit(main())
