# Changelog

## 1.0.1

- Corrected `rank_correlation_dn` and `rank_correlation_viirs` in `data/lights_vs_built.csv`. Squares with equal values, mostly those with no roofs, were ranked in an arbitrary order; they now share one rank. The correlation of light with built-up surface is higher than published: 0.70 to 0.78 instead of 0.51 to 0.61 for the harmonised lights, 0.81 to 0.82 instead of 0.68 to 0.71 for VIIRS.
- Rounding no longer depends on the library version. One value in `checks/empty_desert.csv` moves by 0.001.
- The tables rebuild byte for byte with numpy 2.0.2 and 2.4.6.

## 1.0.0

First release: VIIRS light 2012 to 2024, harmonised index 1992 to 2024, the 1 km grid, light against built-up surface, five checks, three charts and an animation.
