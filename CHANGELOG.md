# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

- New page with a year slider, 1992 to 2024, in English and Arabic: https://taza-ae.github.io/dubai-night-lights/. It
  shows the change of sensor in 2014 on the slider and on the chart, and compares any two years.
- The search for a new year follows the Zenodo data set to its latest version. Before, it asked one fixed version and
  would never have seen a new one.
- The look at the sources runs every month and leaves a dated line for each source in `checks/last_checked.csv`.
- The growth of light over empty desert (9% to 47% of squares) now carries its caveat wherever it is quoted: the
  largest jump came in the single year 2019 and may be a change of filter.
- `data/meta.json` names the Zenodo record the tables were built from. The yearly tables and the grid have not changed.

## 1.0.1

- Corrected `rank_correlation_dn` and `rank_correlation_viirs` in `data/lights_vs_built.csv`. Squares with equal values, mostly those with no roofs, were ranked in an arbitrary order; they now share one rank. The correlation of light with built-up surface is higher than published: 0.70 to 0.78 instead of 0.51 to 0.61 for the harmonised lights, 0.81 to 0.82 instead of 0.68 to 0.71 for VIIRS.
- Rounding no longer depends on the library version. One value in `checks/empty_desert.csv` moves by 0.001.
- The tables rebuild byte for byte with numpy 2.0.2 and 2.4.6.

## 1.0.0

First release: VIIRS light 2012 to 2024, harmonised index 1992 to 2024, the 1 km grid, light against built-up surface, five checks, three charts and an animation.
