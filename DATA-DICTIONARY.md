# Data dictionary

Every column of every table. Files are UTF-8 CSV with a header row; an empty cell means no value.

## `data/viirs_by_year.csv`

Light seen by VIIRS over the Dubai region, one row a year, 2012 on (2012 covers April to December).

| Column | Meaning |
|---|---|
| `year` | Year |
| `copy` | Open copy of the VIIRS composite used: openlandmap, worldpop, or openlandmap_whole_units |
| `eog_version` | Version of EOG's VNL product |
| `composite` | vcm = no stray-light correction, vcmsl = corrected |
| `months` | Months covered |
| `sum_of_lights` | Sum of radiance over land (nW/cm²/sr × km²) |
| `sum_of_lights_with_sea` | The same with sea and unmapped ground included (nW/cm²/sr × km²) |
| `mean_radiance_land` | Mean radiance of land (nW/cm²/sr) |
| `lit_km2` | Land at 5 nW/cm²/sr or more (km²) |
| `bright_km2` | Land at 50 nW/cm²/sr or more (km²) |
| `sum_built_by_2000` | Part of sum_of_lights from squares with at least 5 hectares of buildings in 2000 (GHSL) |
| `sum_built_2000_2020` | Part from squares that reached 5 hectares of buildings between 2000 and 2020 |
| `sum_open` | Part from all other squares: roads, ports, airports, sites, parks, desert |
| `brightest_square` | Mean radiance of the brightest 1 km square (nW/cm²/sr) |

## `data/harmonized_by_year.csv`

Harmonised DMSP and VIIRS night lights over Dubai's land, one row a year, 1992 on, on the DMSP scale of 0 to 63.

| Column | Meaning |
|---|---|
| `year` | Year |
| `kind` | calDMSP = DMSP measured and calibrated; simVIIRS = VIIRS brought onto the DMSP scale |
| `satellite` | Satellite behind the year |
| `sum_dn` | Sum of values over land (scale value × km²) |
| `lit_km2` | Land under the glow: value of 30 or more (km²) |
| `bright_km2` | Land at 50 or more (km²) |
| `saturated_km2` | Land at the ceiling, 62 or more (km²); zero for 2004 to 2010 is a calibration artefact |
| `sum_built_by_2000` | Part of sum_dn from squares with at least 5 hectares of buildings in 2000 (GHSL) |
| `sum_built_2000_2020` | Part from squares built up between 2000 and 2020 |
| `sum_open` | Part from all other squares |

## `data/threshold_sensitivity.csv`

Land above different brightness thresholds, every year, for both series.

| Column | Meaning |
|---|---|
| `series` | viirs_radiance or harmonized_dn |
| `year` | Year |
| `threshold` | Threshold: nW/cm²/sr for viirs_radiance, scale value for harmonized_dn |
| `area_km2` | Land at or above the threshold (km²) |

## `data/lights_vs_built.csv`

Night lights against built-up surface (GHSL) for the epochs 1995 to 2020.

| Column | Meaning |
|---|---|
| `epoch` | GHSL epoch |
| `built_kind` | observed or interpolated, as GHSL states |
| `built_km2` | Built-up surface (km²) |
| `lights_kind` | Kind of harmonised lights that year |
| `lit_km2` | Land under the glow, 30 or more on the DMSP scale (km²) |
| `lit_per_built` | lit_km2 divided by built_km2 |
| `sum_dn` | Sum of harmonised values over land |
| `built_squares_lit_pct` | Built-up squares that are under the glow (%) |
| `lit_outside_built_squares_pct` | Share of land under the glow that lies outside built-up squares (%) |
| `rank_correlation_dn` | Spearman correlation of harmonised value and built-up surface across squares |
| `viirs_sum_of_lights` | Sum of VIIRS radiance over land (nW/cm²/sr × km²) |
| `viirs_per_built_km2` | VIIRS sum divided by built-up km² |
| `rank_correlation_viirs` | Spearman correlation of VIIRS radiance and built-up surface across squares |

## `checks/empty_desert.csv`

How much light reaches 720 squares with no roof within 3 km.

| Column | Meaning |
|---|---|
| `series` | viirs_radiance or harmonized_dn |
| `year` | Year |
| `squares` | Squares counted |
| `mean` | Mean value |
| `p99` | 99th percentile |
| `squares_lit_pct` | Squares with any light (%) |

## `checks/saturation.csv`

VIIRS radiance of the squares that sit at the ceiling of the DMSP scale.

| Column | Meaning |
|---|---|
| `year` | Year |
| `squares_at_dn_62_or_more` | Squares at 62 or more |
| `viirs_p10` | 10th percentile of their VIIRS radiance |
| `viirs_median` | Median |
| `viirs_p90` | 90th percentile |
| `viirs_max` | Highest |

## `checks/sea_and_unmapped.csv`

Light outside the land mask, by year.

| Column | Meaning |
|---|---|
| `year` | Year |
| `sum_with_sea` | Sum of radiance, everything included |
| `sum_outside_land_mask` | Part outside the land mask |
| `outside_land_mask_pct` | The same as a share (%) |
| `sum_all_sea_squares` | Part in squares with no land at all |
| `all_sea_squares` | Number of such squares |

## `checks/sensor_join_2013.csv`

2013 measured two ways: DMSP, and VIIRS on the DMSP scale.

| Column | Meaning |
|---|---|
| `measure` | What is compared |
| `dmsp_2013` | From DMSP |
| `viirs_on_dmsp_scale_2013` | From VIIRS |
| `difference_pct` | Difference (%) |

## `checks/last_checked.csv`

When each open source was last asked for something newer, and what it held. Written every month by `scripts/look.py`.

| Column | Meaning |
|---|---|
| `source` | Source asked |
| `looked_on` | Day of the last answer |
| `version` | Version the source shows as its latest |
| `newest_year` | Newest year in that version |

## `checks/viirs_copies.csv`

Two open copies of the VIIRS composite compared over Dubai's land.

| Column | Meaning |
|---|---|
| `year` | Year |
| `openlandmap_sum` | Sum of radiance, OpenLandMap copy |
| `worldpop_sum` | Sum of radiance, WorldPop copy |
| `difference_pct` | Difference (%) |
| `square_correlation` | Correlation across squares |
| `median_abs_difference_lit_squares` | Median absolute difference in lit squares (nW/cm²/sr) |

## `data/grid/cells.csv`

The 1 km squares, the same as in dubai-from-space.

| Column | Meaning |
|---|---|
| `cell` | Square name, E{km east}N{km north} in UTM zone 40N |
| `lon` | Longitude of the centre |
| `lat` | Latitude of the centre |
| `region_ha` | Hectares of the square inside the region |
| `land_share` | Share of the square that is land (0 to 1) |
| `class` | built_by_2000, built_2000_2020 or open |

## `data/grid/viirs_radiance_by_year.csv`

VIIRS radiance of each 1 km square (rows) and year (columns), nW/cm²/sr, averaged over the part of the square inside the region, with sea counted as zero.

| Column | Meaning |
|---|---|
| `cell` | Square name |
| one column a year, `2012` on | Mean radiance in that year (nW/cm²/sr) |

## `data/grid/harmonized_dn_by_year.csv`

Harmonised value of each 1 km square (rows) and year (columns), 0 to 63, with sea counted as zero.

| Column | Meaning |
|---|---|
| `cell` | Square name |
| one column a year, `1992` on | Mean value in that year (0 to 63) |
