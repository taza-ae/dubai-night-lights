"""The page in docs/ says what the tables say. Plain Python 3, no packages."""
import csv
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import page_data  # noqa: E402


def rows(*p):
    with open(os.path.join(ROOT, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(name):
    with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as f:
        return f.read()


class Page(unittest.TestCase):
    PAGES = ("index.html", "ar.html")

    def test_page_data_are_packed_from_these_tables(self):
        self.assertEqual(json.loads(text("data.js")[len("window.NIGHT="):-2]), json.loads(json.dumps(page_data.pack())))

    def test_squares_unpack_to_the_grid(self):
        d, a = page_data.pack(), page_data.ALPHABET
        grid = {r["cell"]: r for r in rows("data", "grid", "harmonized_dn_by_year.csv")}
        step = 4 + len(d["years"])
        self.assertEqual(len(d["squares"]) % step, 0)
        for i in range(0, len(d["squares"]), step * 97):
            s = d["squares"][i:i + step]
            x, y = a.index(s[0]) * 64 + a.index(s[1]), a.index(s[2]) * 64 + a.index(s[3])
            r = grid["E%dN%d" % (d["west"] + x, d["north"] - y)]
            for year, c in zip(d["years"], s[4:]):
                self.assertLessEqual(abs(a.index(c) - float(r[str(year)])), 0.51)

    def test_numbers_in_the_text(self):
        glow = {r["year"]: float(r["lit_km2"]) for r in rows("data", "harmonized_by_year.csv")}
        light = {r["year"]: float(r["sum_of_lights"]) for r in rows("data", "viirs_by_year.csv")}
        desert = {r["year"]: float(r["squares_lit_pct"]) for r in rows("checks", "empty_desert.csv") if r["series"] == "viirs_radiance"}
        join = {r["measure"]: r for r in rows("checks", "sensor_join_2013.csv")}["lit_km2"]
        say = ["{:,.0f}".format(x) for x in (glow["1992"], glow["2024"], glow["2013"], float(join["viirs_on_dmsp_scale_2013"]) + 0.01)]
        say += ["%.0f%%" % (100 * (light["2024"] / light["2013"] - 1)), "%.1f%%" % (100 * (1 - light["2020"] / light["2019"])),
                "%.0f%%" % desert["2013"], "%.0f%%" % desert["2024"]]
        for page in self.PAGES:
            for x in say:
                self.assertIn(x, text(page), page)
        self.assertEqual(max(desert, key=lambda y: desert[y] - desert.get(str(int(y) - 1), desert[y])), "2019")

    def test_the_change_of_sensor_is_on_the_page(self):
        satellites = {int(r["year"]): r["satellite"] for r in rows("data", "harmonized_by_year.csv")}
        self.assertNotEqual(satellites[2013], satellites[2014])
        self.assertIn("NEW_SENSOR = 2014", text("page.js"))
        for page in self.PAGES:
            self.assertIn("1992–2013", text(page))
            self.assertIn("2014–2024", text(page))

    def test_nothing_is_loaded_from_elsewhere(self):
        for page in self.PAGES:
            for src in re.findall(r"<(?:script|img)[^>]+src=\"([^\"]+)\"|<link rel=\"(?:stylesheet|icon|preload)\" href=\"([^\"]+)\"", text(page)):
                self.assertFalse("".join(src).startswith("http"), src)
        self.assertNotIn("http", re.sub(r"http://www\.w3\.org/2000/svg", "", text("page.css") + text("page.js")))


if __name__ == "__main__":
    unittest.main()
