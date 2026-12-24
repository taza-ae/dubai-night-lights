"""Data checks that run in GitHub Actions. Plain Python 3, no packages: python -m unittest discover -s tests"""
import csv
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


class Lights(unittest.TestCase):
    def setUp(self):
        self.v = rows("data", "viirs_by_year.csv")
        self.h = rows("data", "harmonized_by_year.csv")

    def test_years_have_no_gaps(self):
        for t, first in ((self.v, 2012), (self.h, 1992)):
            ys = [int(r["year"]) for r in t]
            self.assertEqual(ys, list(range(first, ys[-1] + 1)))
            self.assertGreaterEqual(ys[-1], 2024)

    def test_classes_add_up(self):
        for t, total in ((self.v, "sum_of_lights"), (self.h, "sum_dn")):
            for r in t:
                parts = sum(float(r[c]) for c in ("sum_built_by_2000", "sum_built_2000_2020", "sum_open"))
                self.assertAlmostEqual(parts, float(r[total]), delta=3, msg=r["year"])

    def test_no_unit_slips(self):
        """A file read in the wrong unit would move the total by a factor of ten."""
        s = [float(r["sum_of_lights"]) for r in self.v]
        for a, b in zip(s, s[1:]):
            self.assertTrue(0.7 < b / a < 1.4, (a, b))

    def test_areas_are_nested(self):
        for r in self.v:
            self.assertLessEqual(float(r["bright_km2"]), float(r["lit_km2"]))
            self.assertLess(float(r["lit_km2"]), 3891)
        for r in self.h:
            self.assertLessEqual(float(r["saturated_km2"]), float(r["bright_km2"]))
            self.assertLessEqual(float(r["bright_km2"]), float(r["lit_km2"]))

    def test_thresholds_match_the_yearly_table(self):
        t = {(r["series"], r["year"], float(r["threshold"])): float(r["area_km2"]) for r in rows("data", "threshold_sensitivity.csv")}
        for r in self.v:
            self.assertAlmostEqual(t["viirs_radiance", r["year"], 5.0], float(r["lit_km2"]), delta=0.2)

    def test_grid_matches_totals(self):
        """Sea counts as zero in the grid, so its sum is the land total."""
        cells = {r["cell"]: r for r in rows("data", "grid", "cells.csv")}
        g = rows("data", "grid", "viirs_radiance_by_year.csv")
        self.assertEqual(set(cells), {r["cell"] for r in g})
        self.assertEqual(len(cells), 5226)
        for r in self.v:
            total = sum(float(c[r["year"]]) * float(cells[c["cell"]]["region_ha"]) / 100 for c in g)
            self.assertAlmostEqual(total / float(r["sum_of_lights"]), 1, delta=0.005, msg=r["year"])

    def test_scale_of_harmonised_values(self):
        for r in rows("data", "grid", "harmonized_dn_by_year.csv"):
            for k, x in r.items():
                if k != "cell":
                    self.assertTrue(0 <= float(x) <= 63)

    def test_two_copies_agree(self):
        c = rows("checks", "viirs_copies.csv")
        self.assertGreaterEqual(len(c), 9)
        for r in c:
            self.assertLess(abs(float(r["difference_pct"])), 1.5, r["year"])
            self.assertGreater(float(r["square_correlation"]), 0.97, r["year"])

    def test_headline_numbers(self):
        v = {int(r["year"]): float(r["sum_of_lights"]) for r in self.v}
        self.assertEqual(round(100 * (v[2024] / v[2013] - 1)), 67)
        self.assertEqual(round(100 * (v[2020] / v[2019] - 1), 1), -2.7)
        h = {int(r["year"]): float(r["lit_km2"]) for r in self.h}
        self.assertEqual((round(h[1992]), round(h[2024])), (694, 2858))

    def test_no_names_of_places(self):
        for r in rows("data", "grid", "cells.csv"):
            self.assertRegex(r["cell"], r"^E\d{3}N\d{4}$")


class Repository(unittest.TestCase):
    NAME = "dubai-night-lights"

    def tables(self):
        for base in ("data", "checks"):
            for d, _, files in os.walk(os.path.join(ROOT, base)):
                for f in files:
                    if f.endswith(".csv"):
                        yield os.path.join(d, f)

    def test_every_column_is_described(self):
        c = json.loads(text(".github", "editions", self.NAME, "columns.json"))
        for p in self.tables():
            with open(p, newline="", encoding="utf-8") as f:
                head = next(csv.reader(f))
            self.assertEqual(set(head) - {"year"}, set(c[os.path.basename(p)]["columns"]) - {"year"}, p)

    def test_no_empty_or_ragged_tables(self):
        for p in self.tables():
            with open(p, newline="", encoding="utf-8") as f:
                r = list(csv.reader(f))
            self.assertGreater(len(r), 1, p)
            self.assertEqual({len(x) for x in r}, {len(r[0])}, p)

    def test_local_links_exist(self):
        for doc in ("README.md", "METHOD.md", "SOURCES.md", "LICENSE.md", "docs/index.html", "docs/ar.html"):
            for link in re.findall(r"\]\(([^)#]+)\)|(?:src|srcset)=\"([^\"]+)\"", text(*doc.split("/"))):
                link = link[0] or link[1]
                if not link.startswith("http"):
                    self.assertTrue(os.path.exists(os.path.join(ROOT, os.path.dirname(doc), link)), doc + " -> " + link)

    def test_edition_limits(self):
        e = json.loads(text(".github", "editions", self.NAME, "edition.json"))
        self.assertTrue(6 <= len(e["title"]) <= 50 and 20 <= len(e["subtitle"]) <= 80 and 5 <= len(e["notebook_title"]) <= 50)
        self.assertNotIn(":", e["pretty_name"])
        for c in e["hf_configs"]:
            self.assertTrue(os.path.exists(os.path.join(ROOT, c["data_files"])), c)
        self.assertLess(os.path.getsize(os.path.join(ROOT, e["cover"])), 1000000)


if __name__ == "__main__":
    unittest.main()
