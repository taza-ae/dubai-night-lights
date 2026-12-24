#!/usr/bin/env python3
"""Ask the three open sources whether they hold something our tables do not. Plain Python, small requests, no rasters.

    python scripts/look.py            # writes checks/last_checked.csv, prints new=true or new=false

The answer is compared with the tables themselves, so a year that could not be built stays "new" until it is in.

Zenodo gives every new version of a data set its own record number. Asking a fixed record would show the old version
for ever, so the search starts from the number that all versions share and follows it to the latest one.
"""
import datetime as dt
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "checks", "last_checked.csv")
FIELDS = ["source", "looked_on", "version", "newest_year"]

OLM_ALL_VERSIONS = 7750174        # https://doi.org/10.5281/zenodo.7750174 always leads to the newest version
OLM_LATEST = f"https://zenodo.org/api/records/{OLM_ALL_VERSIONS}/versions/latest"
OLM_FIRST = 2012                  # earlier years in that data set are extrapolated, not observed
OLM_NAME = re.compile(r"^nightlights\.average_viirs\.v\d+_m_500m_s_(\d{4})0101_(\d{4})1231_go_epsg4326_v(\d+)\.tif$")
FIGSHARE = "https://api.figshare.com/v2/articles/9828827"
HARMONIZED_NAME = re.compile(r"^Harmonized_DN_NTL_(\d{4})_(calDMSP|simVIIRS)\.tif$")
WORLDPOP = ("https://data.worldpop.org/GIS/Covariates/Global_2015_2030/ARE/VIIRS/v1/fvf/"
            "are_viirs_fvf_{y}_100m_v1.tif")
WORLDPOP_FIRST = 2015
UA = {"User-Agent": "dubai-night-lights build script"}


def http(url, method="GET", tries=4, timeout=120):
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=method), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            last = e
        except Exception as e:
            last = e
        time.sleep(5 + 10 * k)
    raise RuntimeError("%s: %s" % (url, last))


def olm_files(record):
    """{year: download address} of the yearly averages in a Zenodo record, the newest file of each year."""
    best = {}
    for f in record["files"]:
        m = OLM_NAME.match(f["key"])
        if m and m.group(1) == m.group(2) and int(m.group(1)) >= OLM_FIRST:
            y, made = int(m.group(1)), int(m.group(3))
            if y not in best or made > best[y][0]:
                best[y] = (made, f["links"]["self"])
    years = sorted(best)
    if not years or years != list(range(OLM_FIRST, years[-1] + 1)):
        raise ValueError("the OpenLandMap record has gaps or new file names: %s" % years)
    return {y: best[y][1] for y in years}


def olm_latest():
    record = json.loads(http(OLM_LATEST))
    return record, olm_files(record)


def look_olm():
    record, files = olm_latest()
    return "%s, record %s" % (record["metadata"].get("version", ""), record["id"]), max(files)


def look_harmonized():
    article = json.loads(http(FIGSHARE))
    years = [int(m.group(1)) for m in (HARMONIZED_NAME.match(f["name"]) for f in article["files"]) if m]
    return "version %s" % article["version"], max(years)


def look_worldpop():
    y = WORLDPOP_FIRST
    while True:
        try:
            http(WORLDPOP.format(y=y), "HEAD")
        except urllib.error.HTTPError:
            break
        y += 1
    if y == WORLDPOP_FIRST:
        raise ValueError("WorldPop has moved its files")
    return "v1", y - 1


SOURCES = {"OpenLandMap copy of VIIRS (Zenodo)": look_olm,
           "Harmonised DMSP and VIIRS (figshare)": look_harmonized,
           "WorldPop copy of VIIRS": look_worldpop}


def in_tables(root=ROOT):
    """What the tables of this repository were built from, in the same words as the log."""
    def rows(*p):
        with open(os.path.join(root, *p), newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    with open(os.path.join(root, "data", "meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    olm, harmonized, worldpop = SOURCES
    return {olm: str(meta["openlandmap_record"]),
            harmonized: "version %s" % meta["harmonized_figshare_version"],
            worldpop: max(r["year"] for r in rows("checks", "viirs_copies.csv"))}


def news(log, tables):
    """Sources that hold a version or a year the tables were not built from."""
    olm, harmonized, worldpop = SOURCES
    out = []
    for r in log:
        s = r["source"]
        if s == olm and not r["version"].endswith("record " + tables[s]) or \
                s == harmonized and r["version"] != tables[s] or \
                s == worldpop and int(r["newest_year"]) > int(tables[s]):
            out.append(s)
    return out


def main():
    log = {}
    if os.path.exists(LOG):
        with open(LOG, newline="", encoding="utf-8") as f:
            log = {r["source"]: r for r in csv.DictReader(f)}
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    silent = []
    for name, ask in SOURCES.items():
        try:
            version, year = ask()
            log[name] = dict(zip(FIELDS, (name, today, version, str(year))))
            print("%s: %s, newest year %s" % (name, version, year))
        except Exception as e:                     # the row keeps the date of the last real answer
            silent.append(name)
            print("%s: no answer, %s" % (name, e))
    rows = [log[n] for n in SOURCES if n in log]
    with open(LOG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    new = news(rows, in_tables())
    print("new=" + ("true" if new else "false"), "; ".join(new))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("new=%s\nsilent=%s\n" % ("true" if new else "false", "; ".join(silent)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
