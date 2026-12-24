#!/usr/bin/env python3
"""Build every table of dubai-night-lights from the cache that scripts/fetch.py fills.

    python scripts/build.py --cache cache --out .

Method in short (METHOD.md has the reasons):
  * The region and the 1 km squares are those of taza-ae/dubai-from-space (UTM zone 40N).
  * Every square is sampled at 100 points, one per hectare; a raster's value at a point is the value
    of the pixel that holds it. A square's value is the mean of its points.
  * VIIRS radiance (nW/cm2/sr): OpenLandMap copy for 2012-2021, WorldPop copy for 2022-2023, and
    OpenLandMap again (whole radiance units) for years WorldPop has not published. Points that
    WorldPop does not map (sea) count as dark in the yearly series, so all years cover the same ground.
  * Harmonised lights (digital number 0-63): Li et al., calibrated DMSP to 2013, VIIRS on the DMSP
    scale from 2014.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys

import numpy as np
import rasterio
from pyproj import Transformer

POINTS_PER_SIDE = 10              # 10 x 10 points per 1 km square: one per hectare
VIIRS_LIT = 5.0                   # nW/cm2/sr: clearly lit
VIIRS_BRIGHT = 50.0               # nW/cm2/sr: city-centre bright
VIIRS_THRESHOLDS = [1, 2, 5, 10, 20, 50, 100]
DN_LOW = 8                        # the authors advise digital numbers above 7
DN_LIT = 30                       # the glow footprint used here; lower values fill the whole region after 2016
DN_BRIGHT = 50
DN_SATURATED = 62                 # DMSP stops at 63
DN_THRESHOLDS = [8, 20, 30, 40, 50, 62]
BUILT_HA = 5.0                    # a square is "built" when roofs cover at least 5 ha of it (GHSL)
VIIRS_STRAY_LIGHT_FROM = 2014     # annual VNL V2: vcm for 2012-2013, stray-light corrected (vcmsl) from 2014
VNL_V22_FROM = 2022               # EOG's version 2.2 starts here
OLM_TENTHS_UNTIL = 2021           # the OpenLandMap files hold radiance x 10 to 2021, whole units after
DMSP_SATELLITE = {**{y: "F10" for y in range(1992, 1995)}, **{y: "F12" for y in range(1995, 1997)},
                  **{y: "F14" for y in range(1997, 2004)}, **{y: "F16" for y in range(2004, 2010)},
                  **{y: "F18" for y in range(2010, 2014)}}


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def r(x, n=1):
    """Round for the tables; an empty cell for a missing value.

    The first rounding drops floating-point noise, so a mean of exactly 0.25 or 2.5 rounds the same way
    under every numpy version.
    """
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return ""
    v = round(round(float(x), 9), n)
    return int(v) if n == 0 else v


class Sampler:
    """Point samples of the 1 km squares, as pixel lookups into rasters in WGS 84."""

    def __init__(self, cells):
        n = POINTS_PER_SIDE
        step = 1000.0 / n
        off = (np.arange(n) + 0.5) * step
        ox, oy = np.meshgrid(off, off)
        east = np.array([int(re.match(r"E(\d+)N(\d+)", c["cell"]).group(1)) for c in cells]) * 1000.0
        north = np.array([int(re.match(r"E(\d+)N(\d+)", c["cell"]).group(2)) for c in cells]) * 1000.0
        x = east[:, None] + ox.ravel()[None, :]
        y = north[:, None] + oy.ravel()[None, :]
        tr = Transformer.from_crs("EPSG:32640", "EPSG:4326", always_xy=True)
        self.lon, self.lat = tr.transform(x, y)

    def sample(self, path, scale=1.0):
        with rasterio.open(path) as ds:
            a = ds.read(1).astype("f8")
            if ds.nodata is not None:
                a[a == ds.nodata] = np.nan
            t = ds.transform
        col = np.floor((self.lon - t.c) / t.a).astype(int)
        row = np.floor((self.lat - t.f) / t.e).astype(int)
        if col.min() < 0 or row.min() < 0 or col.max() >= a.shape[1] or row.max() >= a.shape[0]:
            raise ValueError("%s does not cover the grid" % path)
        return a[row, col] * scale


def average_ranks(a):
    """Ranks from 1, equal values share the mean of their ranks. Values are compared to nine decimals."""
    _, index, count = np.unique(np.round(a, 9), return_inverse=True, return_counts=True)
    last = np.cumsum(count)
    return (last - (count - 1) / 2.0)[index.ravel()]


def spearman(a, b):
    return float(np.corrcoef(average_ranks(a), average_ranks(b))[0, 1])


def describe_years(out, table, words, years):
    """Keep the column descriptions of the editions in step with the years of a wide table."""
    path = os.path.join(out, ".github/editions/dubai-night-lights/columns.json")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    c[table]["columns"] = {"cell": c[table]["columns"]["cell"], **{str(y): words % y for y in years}}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    C, O = args.cache, args.out
    src = json.load(open(os.path.join(C, "sources.json")))

    cells = read_csv(os.path.join(C, "from_space_cells.csv"))
    built_rows = {x["cell"]: x for x in read_csv(os.path.join(C, "from_space_built_ha_by_epoch.csv"))}
    built_region = {int(x["epoch"]): x for x in read_csv(os.path.join(C, "from_space_built_by_epoch.csv"))}
    ids = [c["cell"] for c in cells]
    area = np.array([float(c["region_ha"]) for c in cells]) / 100.0          # km2 of each square in the region
    built = {e: np.array([float(built_rows[i][str(e)]) for i in ids]) for e in (1990, 2000, 2005, 2010, 2015, 2020, 2030)}
    cls = np.where(built[2000] >= BUILT_HA, "built_by_2000", np.where(built[2020] >= BUILT_HA, "built_2000_2020", "open"))
    S = Sampler(cells)
    npts = POINTS_PER_SIDE ** 2

    # ---- VIIRS radiance -------------------------------------------------------------------------------
    olm = {}
    for p in sorted(glob.glob(os.path.join(C, "viirs_olm_*.tif"))):
        y = int(re.search(r"(\d{4})", os.path.basename(p)).group(1))
        olm[y] = S.sample(p, 0.1 if y <= OLM_TENTHS_UNTIL else 1.0)
    wp = {int(re.search(r"(\d{4})", os.path.basename(p)).group(1)): S.sample(p)
          for p in sorted(glob.glob(os.path.join(C, "viirs_wp_*.tif")))}
    land = np.isfinite(wp[min(wp)])
    for y in wp:
        if not np.array_equal(np.isfinite(wp[y]), land):
            raise ValueError("WorldPop land mask changed in %d" % y)
    land_share = land.mean(axis=1)
    viirs_years = sorted(set(olm) | set(wp))
    viirs_pts, viirs_copy = {}, {}
    for y in viirs_years:
        if y in olm and y <= OLM_TENTHS_UNTIL:
            viirs_pts[y] = np.where(land, olm[y], 0.0)
            viirs_copy[y] = "openlandmap"
        elif y in wp:
            viirs_pts[y] = np.where(land, wp[y], 0.0)
            viirs_copy[y] = "worldpop"
        else:
            viirs_pts[y] = np.where(land, olm[y], 0.0)
            viirs_copy[y] = "openlandmap_whole_units"
    # A wrong scale would show as a tenfold step: stop the build if a year leaves the plausible range.
    for a, b in zip(viirs_years[:-1], viirs_years[1:]):
        step = viirs_pts[b].sum() / viirs_pts[a].sum()
        if not 0.7 < step < 1.4:
            raise ValueError("VIIRS total changes %.2f times from %d to %d: check the scale" % (step, a, b))
    viirs_cell = {y: viirs_pts[y].mean(axis=1) for y in viirs_years}

    def sol(v):
        return float((v * area).sum())

    rows = []
    for y in viirs_years:
        p, c = viirs_pts[y], viirs_cell[y]
        row = [y, viirs_copy[y], "V2.2" if y >= VNL_V22_FROM else "V2.1",
               "vcmsl" if y >= VIIRS_STRAY_LIGHT_FROM else "vcm",
               "from April" if y == 2012 else "full year",
               r(sol(c), 0),
               r(sol(olm[y].mean(axis=1)), 0) if viirs_copy[y] == "openlandmap" else "",
               r(sol(c) / float((area * land_share).sum()), 2),
               r(float(((p >= VIIRS_LIT).mean(axis=1) * area).sum()), 1),
               r(float(((p >= VIIRS_BRIGHT).mean(axis=1) * area).sum()), 1)]
        for k in ("built_by_2000", "built_2000_2020", "open"):
            row.append(r(sol(np.where(cls == k, c, 0.0)), 0))
        row.append(r(float(c.max()), 1))
        rows.append(row)
    write_csv(os.path.join(O, "data/viirs_by_year.csv"),
              ["year", "copy", "eog_version", "composite", "months", "sum_of_lights", "sum_of_lights_with_sea",
               "mean_radiance_land", "lit_km2", "bright_km2", "sum_built_by_2000", "sum_built_2000_2020",
               "sum_open", "brightest_square"], rows)

    # ---- Harmonised digital numbers -------------------------------------------------------------------
    dn_all = {int(y): S.sample(os.path.join(C, "harmonized_%s.tif" % y)) for y in sorted(src["harmonized"])}
    dn = {y: np.where(land, v, 0.0) for y, v in dn_all.items()}      # the same ground as the VIIRS series
    dn_kind = {int(y): v["kind"] for y, v in src["harmonized"].items()}
    dn_years = sorted(dn)
    dn_cell = {y: dn[y].mean(axis=1) for y in dn_years}

    def lit_sum(p):
        return float((np.where(p >= DN_LOW, p, 0.0).mean(axis=1) * area).sum())

    rows = []
    for y in dn_years:
        p = dn[y]
        lit_pts = np.where(p >= DN_LOW, p, 0.0)
        row = [y, dn_kind[y], DMSP_SATELLITE.get(y, "Suomi NPP"),
               r(lit_sum(p), 0),
               r(float(((p >= DN_LIT).mean(axis=1) * area).sum()), 1),
               r(float(((p >= DN_BRIGHT).mean(axis=1) * area).sum()), 1),
               r(float(((p >= DN_SATURATED).mean(axis=1) * area).sum()), 1)]
        for k in ("built_by_2000", "built_2000_2020", "open"):
            row.append(r(float((np.where(cls == k, lit_pts.mean(axis=1), 0.0) * area).sum()), 0))
        rows.append(row)
    write_csv(os.path.join(O, "data/harmonized_by_year.csv"),
              ["year", "kind", "satellite", "sum_dn", "lit_km2", "bright_km2", "saturated_km2",
               "sum_built_by_2000", "sum_built_2000_2020", "sum_open"], rows)

    # ---- Thresholds -----------------------------------------------------------------------------------
    rows = []
    for y in viirs_years:
        for t in VIIRS_THRESHOLDS:
            rows.append(["viirs_radiance", y, t, r(float(((viirs_pts[y] >= t).mean(axis=1) * area).sum()), 1)])
    for y in dn_years:
        for t in DN_THRESHOLDS:
            rows.append(["harmonized_dn", y, t, r(float(((dn[y] >= t).mean(axis=1) * area).sum()), 1)])
    write_csv(os.path.join(O, "data/threshold_sensitivity.csv"), ["series", "year", "threshold", "area_km2"], rows)

    # ---- Grid -----------------------------------------------------------------------------------------
    write_csv(os.path.join(O, "data/grid/cells.csv"),
              ["cell", "lon", "lat", "region_ha", "land_share", "class"],
              [[c["cell"], c["lon"], c["lat"], c["region_ha"], r(land_share[i], 2), cls[i]] for i, c in enumerate(cells)])
    write_csv(os.path.join(O, "data/grid/viirs_radiance_by_year.csv"), ["cell"] + viirs_years,
              [[ids[i]] + [r(viirs_cell[y][i], 1) for y in viirs_years] for i in range(len(ids))])
    write_csv(os.path.join(O, "data/grid/harmonized_dn_by_year.csv"), ["cell"] + dn_years,
              [[ids[i]] + [r(dn_cell[y][i], 1) for y in dn_years] for i in range(len(ids))])

    describe_years(O, "viirs_radiance_by_year.csv", "Mean radiance in %d (nW/cm²/sr)", viirs_years)
    describe_years(O, "harmonized_dn_by_year.csv", "Mean value in %d (0 to 63)", dn_years)

    # ---- Lights against built-up surface --------------------------------------------------------------
    rows = []
    for e in (1995, 2000, 2005, 2010, 2015, 2020):
        b = built_region[e]
        be = np.array([float(built_rows[i][str(e)]) for i in ids])
        p = dn[e]
        lit_cell = (p >= DN_LIT).mean(axis=1)
        built_cells = be >= BUILT_HA
        row = [e, b["kind"], b["built_km2"], dn_kind[e],
               r(float((lit_cell * area).sum()), 1),
               r(float((lit_cell * area).sum()) / float(b["built_km2"]), 2),
               r(lit_sum(p), 0),
               r(100 * float((lit_cell[built_cells] * area[built_cells]).sum()) / float(area[built_cells].sum()), 1),
               r(100 * float((lit_cell[~built_cells] * area[~built_cells]).sum()) / float((lit_cell * area).sum()), 1),
               r(spearman(be, dn_cell[e]), 3)]
        if e in viirs_cell:
            row += [r(sol(viirs_cell[e]), 0), r(sol(viirs_cell[e]) / float(b["built_km2"]), 0),
                    r(spearman(be, viirs_cell[e]), 3)]
        else:
            row += ["", "", ""]
        rows.append(row)
    write_csv(os.path.join(O, "data/lights_vs_built.csv"),
              ["epoch", "built_kind", "built_km2", "lights_kind", "lit_km2", "lit_per_built", "sum_dn",
               "built_squares_lit_pct", "lit_outside_built_squares_pct", "rank_correlation_dn",
               "viirs_sum_of_lights", "viirs_per_built_km2", "rank_correlation_viirs"], rows)

    # ---- Checks ---------------------------------------------------------------------------------------
    # 1. Two open copies of the same VIIRS product, same years, same ground.
    rows = []
    for y in sorted(set(olm) & set(wp)):
        a = np.where(land, olm[y], 0.0).mean(axis=1)
        b = np.where(land, wp[y], 0.0).mean(axis=1)
        rows.append([y, r(sol(a), 0), r(sol(b), 0), r(100 * (sol(b) / sol(a) - 1), 2),
                     r(float(np.corrcoef(a, b)[0, 1]), 4), r(float(np.median(np.abs(a - b)[(a > 1) | (b > 1)])), 2)])
    write_csv(os.path.join(O, "checks/viirs_copies.csv"),
              ["year", "openlandmap_sum", "worldpop_sum", "difference_pct", "square_correlation",
               "median_abs_difference_lit_squares"], rows)

    # 2. Lights the land-only series leaves out: sea, and ground WorldPop does not map.
    rows = []
    for y in sorted(y for y in olm if y <= OLM_TENTHS_UNTIL):
        allp = olm[y]
        sea = float((np.where(land, 0.0, allp).mean(axis=1) * area).sum())
        tot = sol(allp.mean(axis=1))
        far = land_share == 0
        rows.append([y, r(tot, 0), r(sea, 0), r(100 * sea / tot, 2),
                     r(float((allp[far].mean(axis=1) * area[far]).sum()), 0), int(far.sum())])
    write_csv(os.path.join(O, "checks/sea_and_unmapped.csv"),
              ["year", "sum_with_sea", "sum_outside_land_mask", "outside_land_mask_pct",
               "sum_all_sea_squares", "all_sea_squares"], rows)

    # 3. Empty desert: squares with no roofs in any GHSL epoch and none within 3 km.
    east = np.array([int(re.match(r"E(\d+)N(\d+)", i).group(1)) for i in ids])
    north = np.array([int(re.match(r"E(\d+)N(\d+)", i).group(2)) for i in ids])
    any_built = np.column_stack([east, north])[built[2030] > 0.5]
    d2 = ((east[:, None] - any_built[:, 0][None, :]) ** 2 + (north[:, None] - any_built[:, 1][None, :]) ** 2).min(axis=1)
    desert = (d2 > 9) & (land_share == 1) & (area > 0.97)
    rows = []
    for y in viirs_years:
        v = viirs_cell[y][desert]
        rows.append(["viirs_radiance", y, int(desert.sum()), r(float(v.mean()), 3), r(float(np.percentile(v, 99)), 2),
                     r(100 * float((v > 0).mean()), 1)])
    for y in dn_years:
        v = dn_cell[y][desert]
        rows.append(["harmonized_dn", y, int(desert.sum()), r(float(v.mean()), 3), r(float(np.percentile(v, 99)), 2),
                     r(100 * float((v >= DN_LOW).mean()), 1)])
    write_csv(os.path.join(O, "checks/empty_desert.csv"),
              ["series", "year", "squares", "mean", "p99", "squares_lit_pct"], rows)

    # 4. The join of the two sensors: 2013 seen by DMSP and by VIIRS on the DMSP scale.
    both = np.where(land, S.sample(os.path.join(C, "harmonized_2013_simVIIRS.tif")), 0.0)
    a, b = dn[2013], both
    rows = []
    for name, f in (("sum_dn", lit_sum),
                    ("above_dn_8_km2", lambda p: float(((p >= DN_LOW).mean(axis=1) * area).sum())),
                    ("lit_km2", lambda p: float(((p >= DN_LIT).mean(axis=1) * area).sum())),
                    ("bright_km2", lambda p: float(((p >= DN_BRIGHT).mean(axis=1) * area).sum())),
                    ("saturated_km2", lambda p: float(((p >= DN_SATURATED).mean(axis=1) * area).sum()))):
        rows.append([name, r(f(a), 1), r(f(b), 1), r(100 * (f(b) / f(a) - 1), 1)])
    rows.append(["square_correlation", "", "", r(float(np.corrcoef(a.mean(axis=1), b.mean(axis=1))[0, 1]), 4)])
    write_csv(os.path.join(O, "checks/sensor_join_2013.csv"),
              ["measure", "dmsp_2013", "viirs_on_dmsp_scale_2013", "difference_pct"], rows)

    # 5. What saturation hides: VIIRS radiance inside the squares DMSP shows as full.
    rows = []
    for y in (2014, 2019, 2024):
        if y in viirs_cell and y in dn_cell:
            sat = dn_cell[y] >= DN_SATURATED
            v = viirs_cell[y][sat]
            rows.append([y, int(sat.sum()), r(float(np.percentile(v, 10)), 1), r(float(np.median(v)), 1),
                         r(float(np.percentile(v, 90)), 1), r(float(v.max()), 1)])
    write_csv(os.path.join(O, "checks/saturation.csv"),
              ["year", "squares_at_dn_62_or_more", "viirs_p10", "viirs_median", "viirs_p90", "viirs_max"], rows)

    meta = {
        "region_km2": r(float(area.sum()), 1),
        "land_km2_worldpop_mask": r(float((area * land_share).sum()), 1),
        "squares": len(ids),
        "points_per_square": npts,
        "viirs_years": [viirs_years[0], viirs_years[-1]],
        "harmonized_years": [dn_years[0], dn_years[-1]],
        "openlandmap_record": src.get("openlandmap_record"),
        "harmonized_figshare_version": src.get("harmonized_version"),
        "harmonized_doi": src.get("harmonized_doi"),
        "thresholds": {"viirs_lit": VIIRS_LIT, "viirs_bright": VIIRS_BRIGHT, "dn_low": DN_LOW, "dn_lit": DN_LIT,
                       "dn_bright": DN_BRIGHT, "dn_saturated": DN_SATURATED, "built_ha": BUILT_HA},
        "squares_by_class": {k: int((cls == k).sum()) for k in ("built_by_2000", "built_2000_2020", "open")},
        "empty_desert_squares": int(desert.sum()),
    }
    with open(os.path.join(O, "data/meta.json"), "w") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(meta))
    return 0


if __name__ == "__main__":
    sys.exit(main())
