# Method

## Region and grid

The region is mainland Dubai emirate with its waters, as cut in
[dubai-from-space](https://github.com/taza-ae/dubai-from-space): 5,226 squares of 1 km in UTM zone 40N (EPSG:32640),
5,033 km² inside the region. Squares are named by the kilometre of their south-west corner, `E{km}N{km}`. The Hatta
exclave is not included.

Each square is sampled at 100 points, 10 by 10, at the nearest pixel of the source raster. The value of a square is the
mean of its points; a total is the sum of square values times the area of the square inside the region.

**Land only.** A point counts as land where WorldPop's own land mask has a value: 3,890 km² in all. Newer islands that
are missing from that mask are left out of the totals. With the sea included the sum is 5 to 6% higher
(`sum_of_lights_with_sea`, `checks/sea_and_unmapped.csv`).

## Series 1: VIIRS radiance, 2012 on

The base product is the yearly night-lights composite of the Earth Observation Group (EOG), Colorado School of Mines:
VNL V2, masked average radiance in nW/cm²/sr, about 500 m. V2.1 covers 2012 to 2021 and V2.2 the years from 2022. Its
makers remove clouds, moonlight, most fires and background noise.

EOG's own archive needs an account, so we read two open copies of the same product:

| Years | Copy used | Units in the file |
|---|---|---|
| 2012 to 2021 | OpenLandMap on Zenodo, v0.4 | radiance × 10 |
| 2022, 2023 | WorldPop Global 2015 to 2030 covariates | radiance |
| 2024 | OpenLandMap on Zenodo, v0.4 | whole radiance units |

The switch from tenths to whole units in the OpenLandMap files is not described with the data. We found it by comparing
the copies, and the build stops if the yearly total ever jumps by more than 40% or falls by more than 30%. For 2015 to
2023, where both copies exist, the totals agree within 1% and the squares correlate at 0.98 to 0.99
(`checks/viirs_copies.csv`).

Known breaks: 2012 starts in April. 2012 and 2013 come from the composite without stray-light correction (`vcm`), later
years from the corrected one (`vcmsl`). Use 2013 as the first year for growth.

`lit_km2` is land at 5 nW/cm²/sr or more, `bright_km2` at 50 or more. `data/threshold_sensitivity.csv` has seven
thresholds, so you can pick your own.

## Series 2: harmonised index, 1992 on

The yearly DMSP satellites (1992 to 2013) and VIIRS (2014 on), brought onto one scale of 0 to 63 by Li, Zhou, Zhao and
Zhao, about 1 km. The authors advise care with values of 7 or less and trust values above 20 more.

We call land "under the glow" at 30 or more. At 8 the index fills the entire region from 2017, desert included, so that
threshold says nothing about the city. All six thresholds are in the sensitivity table.

**The 2013 test.** The authors also publish 2013 as VIIRS would show it on the DMSP scale. Comparing the two over Dubai
gives the size of the step at the sensor change (`checks/sensor_join_2013.csv`):

| Measure | VIIRS version against DMSP |
|---|---:|
| Sum of values | +3.9% |
| Land at 8 or more | +12.1% |
| Land at 30 or more | +5.6% |
| Land at 50 or more | −0.3% |
| Land at the ceiling (62 or more) | −25.2% |

`saturated_km2` is zero for 2004 to 2010. That is an artefact of the calibration for those satellites, not a dimmer city.

## Light against roofs

Built-up surface is the European Commission's GHSL GHS-BUILT-S R2023A as summed in dubai-from-space. A square is
`built_by_2000` if it held at least 5 hectares of buildings in 2000 (543 squares), `built_2000_2020` if it reached that
by 2020 (278), and `open` otherwise (4,405). `open` holds roads, ports, airports, building sites, parks and desert.
Only the 2000 epoch of GHSL in this comparison is observed; the others are interpolated by its makers.

## Empty desert

720 squares have no roofs within 3 km. They show how far glow and noise reach: VIIRS put some light in 9% of them in
2013, 37% in 2021 and 47% in 2024 (`checks/empty_desert.csv`). The largest step, from 17% to 30%, came in the single
year 2019. A mask that lets more dim light through in later years would look the same as real growth, so take this one as
a hint.

## Looking for a new year

Zenodo gives every new version of a data set its own record number, so a script that asks one fixed record would show the
same version for ever. `scripts/look.py` starts from the number all versions share
([10.5281/zenodo.7750174](https://doi.org/10.5281/zenodo.7750174)) and follows it to the latest one; figshare and
WorldPop are asked at their own addresses. The answers are compared with what the tables were built from
(`data/meta.json`) and written to `checks/last_checked.csv` every month.

## Rebuild it

```bash
pip install -r requirements.txt
python scripts/fetch.py --cache cache
python scripts/build.py --cache cache --out .
python scripts/figures.py --cache cache --out .
python -m unittest discover -s tests
```

The first run moves about 200 MB, most of it WorldPop country files that cannot be read in part. Pictures in this
repository use the Geist typeface (SIL Open Font Licence); without it the script falls back to DejaVu Sans.
