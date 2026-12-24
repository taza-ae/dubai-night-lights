"""The monthly look at the sources. Plain Python 3, no network."""
import os
import sys
import unittest
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import look  # noqa: E402

OLM, HARMONIZED, WORLDPOP = look.SOURCES


def record(number, version, years, made=20250904):
    name = "nightlights.average_viirs.v21_m_500m_s_%d0101_%d1231_go_epsg4326_v%d.tif"
    return {"id": number, "metadata": {"version": version},
            "files": [{"key": name % (y, y, made), "links": {"self": "https://zenodo.org/%d/%d/%d" % (number, y, made)}}
                      for y in years] + [{"key": "readme.txt", "links": {"self": "x"}}]}


class Look(unittest.TestCase):
    def test_a_new_version_with_its_own_number_is_found(self):
        """Zenodo numbers every version anew: a new year appears under a record we have never seen."""
        self.assertIn(str(look.OLM_ALL_VERSIONS), look.OLM_LATEST)
        files = look.olm_files(record(99999999, "v0.5", range(2000, 2026), 20260901))
        self.assertEqual((min(files), max(files)), (2012, 2025))
        self.assertEqual(files[2025], "https://zenodo.org/99999999/2025/20260901")

    def test_no_script_holds_a_fixed_zenodo_version(self):
        for name in ("fetch.py", "look.py"):
            with open(os.path.join(ROOT, "scripts", name), encoding="utf-8") as f:
                self.assertNotIn("17294744", f.read(), name)

    def test_the_newest_file_of_a_year_wins(self):
        r = record(1, "v1", range(2012, 2025), 20250904)
        r["files"] += record(1, "v1", [2024], 20260101)["files"]
        self.assertTrue(look.olm_files(r)[2024].endswith("20260101"))

    def test_renamed_files_stop_the_build(self):
        for years in ([], [2012, 2014], [2013, 2014]):
            with self.assertRaises(ValueError):
                look.olm_files(record(1, "v1", years))

    def test_news_is_what_the_tables_do_not_hold(self):
        tables = look.in_tables()
        same = [{"source": OLM, "version": "v0.4, record " + tables[OLM], "newest_year": "2024"},
                {"source": HARMONIZED, "version": tables[HARMONIZED], "newest_year": "2024"},
                {"source": WORLDPOP, "version": "v1", "newest_year": tables[WORLDPOP]}]
        self.assertEqual(look.news(same, tables), [])
        self.assertEqual(look.news([dict(same[0], version="v0.5, record 99999999")], tables), [OLM])
        self.assertEqual(look.news([dict(same[1], version="version 99")], tables), [HARMONIZED])
        self.assertEqual(look.news([dict(same[2], newest_year="2099")], tables), [WORLDPOP])

    def test_a_silent_source_keeps_its_old_date(self):
        import csv
        import tempfile
        old = look.LOG, dict(look.SOURCES)
        with tempfile.TemporaryDirectory() as d:
            look.LOG = os.path.join(d, "log.csv")
            try:
                with open(look.LOG, "w") as f:
                    f.write("source,looked_on,version,newest_year\n%s,2020-01-01,v1,2023\n" % WORLDPOP)

                def silent():
                    raise urllib.error.URLError("down")
                look.SOURCES[OLM] = lambda: ("v0.4, record 1", 2024)
                look.SOURCES[HARMONIZED] = lambda: ("version 10", 2024)
                look.SOURCES[WORLDPOP] = silent
                look.main()
                with open(look.LOG, newline="") as f:
                    log = {r["source"]: r for r in csv.DictReader(f)}
            finally:
                look.LOG = old[0]
                look.SOURCES.update(old[1])
        self.assertEqual(log[WORLDPOP]["looked_on"], "2020-01-01")
        self.assertNotEqual(log[OLM]["looked_on"], "2020-01-01")


if __name__ == "__main__":
    unittest.main()
