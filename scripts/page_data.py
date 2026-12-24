#!/usr/bin/env python3
"""Pack the tables for the page in docs/. Plain Python, no packages.

    python scripts/page_data.py       # data/ and checks/ -> docs/data.js

Each land square of the 1 km grid becomes a short string: column, row, then one character a year. The character is the
harmonised value rounded to a whole number, 0 to 63, which is exactly the alphabet below.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pack():
    land = {r["cell"] for r in rows("data", "grid", "cells.csv") if float(r["land_share"]) > 0}
    grid = [r for r in rows("data", "grid", "harmonized_dn_by_year.csv") if r["cell"] in land]
    years = [k for k in grid[0] if k != "cell"]
    east = [int(r["cell"][1:4]) for r in grid]
    north = [int(r["cell"][5:]) for r in grid]
    west, top = min(east), max(north)
    squares = []
    for r, e, n in zip(grid, east, north):
        x, y = e - west, top - n
        squares.append(ALPHABET[x // 64] + ALPHABET[x % 64] + ALPHABET[y // 64] + ALPHABET[y % 64]
                       + "".join(ALPHABET[int(float(r[k]) + 0.5)] for k in years))
    join = {r["measure"]: r for r in rows("checks", "sensor_join_2013.csv")}["lit_km2"]
    return {
        "west": west, "north": top, "columns": max(east) - west + 1, "rows": top - min(north) + 1,
        "years": [int(y) for y in years],
        "squares": "".join(squares),
        "glow": [{"year": int(r["year"]), "satellite": r["satellite"], "km2": round(float(r["lit_km2"]))}
                 for r in rows("data", "harmonized_by_year.csv")],
        "join": {"old": round(float(join["dmsp_2013"])), "new": round(float(join["viirs_on_dmsp_scale_2013"])),
                 "pct": float(join["difference_pct"])},
        "light": [{"year": int(r["year"]), "total": int(r["sum_of_lights"]), "old": int(r["sum_built_by_2000"]),
                   "mid": int(r["sum_built_2000_2020"]), "rest": int(r["sum_open"])}
                  for r in rows("data", "viirs_by_year.csv")],
    }


def main():
    text = "window.NIGHT=" + json.dumps(pack(), separators=(",", ":")) + ";\n"
    with open(os.path.join(ROOT, "docs", "data.js"), "w", encoding="utf-8") as f:
        f.write(text)
    print("docs/data.js, %d KB" % (len(text) // 1024))


if __name__ == "__main__":
    main()
