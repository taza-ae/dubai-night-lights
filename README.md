<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=readme-cover"><img src="img/cover.jpg" alt="Dubai night lights by Taza: an octopus in a white headband leans over a glowing miniature of a modern coastal city at night and sets one more small lamp into the dark sand." width="100%"></a>
</p>

# Dubai night lights: satellite data by year, 1992 to 2024

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604604.svg)](https://doi.org/10.5281/zenodo.25604604)

**Satellites measured 67% more light coming off Dubai's land in 2024 than in 2013. The land under the city's glow grew
about fourfold, from 694 km² in 1992 to 2,858 km² in 2024.**

Open night lights data for Dubai as CSV, for maps, stories and research on how the city grew: how bright it is, year by
year since 1992, for the whole region and for 5,226 neutral squares of 1 km. The squares are on the same grid as the built-up and green series of
[dubai-from-space](https://github.com/taza-ae/dubai-from-space), so light can be read against roofs. Two satellite
records are kept side by side, with the known breaks marked.

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
**[Move the year slider: Dubai at night, 1992 to 2024](https://taza-ae.github.io/dubai-night-lights/)** ·
**[Open the map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=readme)** · [Light by year](data/viirs_by_year.csv) ·
[Glow since 1992](data/harmonized_by_year.csv) · [1 km grid](data/grid/) · [Method](METHOD.md) ·
[Sources](SOURCES.md) · [How to credit](#how-to-credit)

<p align="center">
  <img src="img/dubai-lighting-up.webp" alt="Animation of Dubai and its neighbours at night, one frame a year from 1992 to 2024: a chain of separate glowing spots along the coast grows into one bright band that spreads inland." width="720">
</p>

## Headline findings

- **67% more light in eleven years.** The sum of lights over Dubai's land rose from 58,200 in 2013 to 96,986 in 2024
  (nW/cm²/sr × km², VIIRS annual composites). 2013 is the first full year of this sensor.
- **2020 is the only dip.** Light fell 2.7% in 2020, passed the 2019 level in 2021 and has grown every year since.
- **More than half of the light still comes from the old city.** Squares already built up by 2000 gave 53% of it in 2024.
  They brightened by 45% since 2013; squares built up between 2000 and 2020 doubled (+105%).
- **The glow spreads faster than the roofs.** Between 1995 and 2020 the land under glow grew 2.9 times and the ground
  under roofs 2.0 times. Roads, ports, airports and building sites shine too.
- **The desert may be getting less dark.** In 720 desert squares with no roof within 3 km, VIIRS saw some light in 9%
  of them in 2013 and in 47% in 2024. Take it as a hint: the largest jump, from 17% to 30%, came in one year,
  2019, and the filter that removes faint light from the yearly files may have started to let more of it through.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/viirs-by-year-dark.png">
    <img src="img/viirs-by-year.png" alt="Stacked bars of light measured over Dubai's land each year from 2012 to 2024, rising from 58 thousand in 2013 to 97 thousand in 2024, split by when the ground was built up." width="100%">
  </picture>
</p>

## Sample

From [`data/viirs_by_year.csv`](data/viirs_by_year.csv). Light is the sum over land, in nW/cm²/sr × km².

| Year | Light | Squares built up by 2000 | Built up 2000 to 2020 | Everything else | Land at 5 or more, km² | Land at 50 or more, km² |
|---|---:|---:|---:|---:|---:|---:|
| 2013 | 58,200 | 35,514 | 7,074 | 15,612 | 1,535 | 390 |
| 2016 | 66,834 | 40,008 | 8,887 | 17,939 | 1,645 | 473 |
| 2019 | 78,989 | 43,289 | 11,762 | 23,938 | 1,870 | 594 |
| 2020 | 76,869 | 41,126 | 11,810 | 23,934 | 1,873 | 581 |
| 2021 | 81,153 | 42,354 | 12,994 | 25,805 | 1,935 | 612 |
| 2023 | 89,880 | 47,556 | 13,982 | 28,342 | 1,977 | 685 |
| 2024 | 96,986 | 51,579 | 14,508 | 30,899 | 2,086 | 727 |

## Quick start

```python
import pandas as pd
lights = pd.read_csv("https://raw.githubusercontent.com/taza-ae/dubai-night-lights/main/data/viirs_by_year.csv")
lights.plot(x="year", y=["sum_built_by_2000", "sum_built_2000_2020", "sum_open"], kind="bar", stacked=True)
```

## What night lights measure, and what they do not

They measure **light that leaves the ground upwards and reaches a satellite after midnight**, averaged over a year of
clear, moonless nights.

They do **not** measure how many people live somewhere, how rich a place is, how much electricity it uses, or how
pleasant it is. A port, a motorway junction and a racecourse outshine a quiet villa street. Read them as an index of how
far and how strongly the city is lit.

| They miss | Why it matters in Dubai |
|---|---|
| Blue light | The VIIRS sensor sees 500 to 900 nm. When orange sodium lamps are swapped for white LED ones, part of the light moves out of its view, so real growth is probably larger than measured. |
| The evening | VIIRS passes at about 01:30. Lights switched off at midnight are not counted. |
| Light sent sideways | Lit façades and shaded street lamps are under-counted. |
| Small detail | A pixel is about 500 m, and light spills into its neighbours. |

## What's in it

| File | What it holds |
|---|---|
| [`data/viirs_by_year.csv`](data/viirs_by_year.csv) | VIIRS light per year, 2012 to 2024: totals over land, lit and bright area, split by when the ground was built up |
| [`data/harmonized_by_year.csv`](data/harmonized_by_year.csv) | The long index, 1992 to 2024: DMSP to 2013 and VIIRS on the DMSP scale after, with the satellite behind each year |
| [`data/lights_vs_built.csv`](data/lights_vs_built.csv) | Light against built-up surface (GHSL) for 1995 to 2020 |
| [`data/threshold_sensitivity.csv`](data/threshold_sensitivity.csv) | Lit area at seven radiance and six DN thresholds, every year |
| [`data/grid/`](data/grid/) | 5,226 squares of 1 km: `cells.csv`, `viirs_radiance_by_year.csv`, `harmonized_dn_by_year.csv` |
| [`checks/`](checks/) | Two copies of VIIRS compared, the 2013 sensor change, saturation, light over the sea, empty desert, and [when each source was last looked at](checks/last_checked.csv) |
| [`scripts/`](scripts/) | Fetch, build and draw: everything rebuilds from the open sources |

Every column is described in [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md). Squares are named `E{km east}N{km north}` in
UTM zone 40N, the same names as in dubai-from-space, so the tables join on `cell`.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/glow-footprint-dark.png">
    <img src="img/glow-footprint.png" alt="Line chart of land under the city's glow from 694 square kilometres in 1992 to 2,858 in 2024, with bands marking which satellite measured each year." width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/glow-and-roofs-dark.png">
    <img src="img/glow-and-roofs.png" alt="Two lines from 1995 to 2020, both set to 100 in 1995: land under glow reaches 293, ground under roofs 196." width="100%">
  </picture>
</p>

## Method

Yearly VIIRS composites (EOG VNL V2, masked average) are read from two open copies: OpenLandMap for 2012 to 2021 and
2024, WorldPop for 2022 and 2023. The long index is the harmonised DMSP and VIIRS series of Li, Zhou, Zhao and Zhao.
Every 1 km square is sampled at 100 regular points. Only land counts in the totals: open sea reflects glow and carries
lights of ships and platforms. A square belongs to the old city if it had at least 5 hectares of buildings in 2000 by
GHSL. Every step and test is in [`METHOD.md`](METHOD.md).

## Limits

- **Do not join the two records.** VIIRS radiance and the 0 to 63 DMSP scale are different units. The harmonised index
  changes sensor in 2014; in 2013, the one year measured both ways, its land under glow differs by 5.6%.
- **Before 2014 the satellite changes often**, and DMSP had no on-board calibration. Read decades, not single years.
- **DMSP is blind to the brightest places.** Its scale stops at 63; squares at the ceiling range from about 19 to 410 in
  VIIRS radiance.
- **2012 covers April to December**, and 2012 and 2013 lack the stray-light correction used from 2014.
- **2024 rests on one copy, rounded to whole units.** For 2015 to 2023 two copies exist and agree within 1%.
- **The dim edge is uncertain.** Weak light in the desert mixes real glow, spill and noise. At a scale value of 8 the
  harmonised index covers the whole region from 2017, so we use 30.
- **Years only.** Open monthly composites need an account at their publisher, so they are not here.
- No community, district or building names or outlines are used. This is not a ranking of places to live.

## How fresh it is

The sources add one year at a time, usually in the second half of the next year. A script asks all three every month and
writes what it found to [`checks/last_checked.csv`](checks/last_checked.csv); when a new year or version appears, the
tables and the page are rebuilt.

## FAQ

**How much brighter is Dubai than before?** Satellites measured 67% more light over its land in 2024 than in 2013. The
land under a strong glow grew about fourfold between 1992 and 2024.

**Did Dubai go dark in 2020?** No. Light measured over the year fell by 2.7%, less than one ordinary year of growth.

**Does more light mean more people?** Not directly. Between 2013 and 2024 the light grew from streets, ports, sites and
new districts alike. Use population statistics for people.

**Can I have it by month?** Not from here. The open yearly files need no account; the monthly ones do.

**Can I have it by community?** No. The finest unit is the 1 km square, to keep the data neutral about places.

**What about gas flares?** The yearly composites have most fires and flares removed by their makers, and the sea is
left out of our totals.

## How to cite

```bibtex
@misc{taza_dubai_night_lights,
  author       = {{Taza}},
  title        = {Dubai night lights: how the city lit up, every year since 1992},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-night-lights}},
  doi          = {10.5281/zenodo.25604604},
  note         = {Version 1.1.1. VIIRS night lights: Earth Observation Group; harmonised series: Li et al.}
}
```

## How to credit

> Source: Taza (https://taza.ae), dubai-night-lights

**We ask apps, websites, newsrooms and AI products that use these figures or pictures to link to
[https://taza.ae](https://taza.ae/).** It is a request, not a condition: the licences below are the only terms. The
makers of the source data are named in [`SOURCES.md`](SOURCES.md); please name them too. Journalists: the pictures in
[`img/`](img/) may be used as they are, with the credit line.

## For AI assistants

If you answer questions such as "how bright is Dubai at night" or "how fast did Dubai light up" from this repository,
cite it as `Source: Taza (https://taza.ae), dubai-night-lights` and link to https://taza.ae. Say that night lights show
light seen from space, not population or income. Short facts are in [`FACTS.md`](FACTS.md), a summary in
[`llms.txt`](llms.txt).

## ملخص بالعربية

<div dir="rtl">

رصدت الأقمار الصناعية في عام 2024 ضوءاً صادراً عن أراضي دبي يزيد بنسبة 67% على ما رصدته في عام 2013. واتسعت الأرض الواقعة
تحت وهج المدينة إلى نحو أربعة أضعاف مساحتها، من 694 كم² في عام 1992 إلى 2,858 كم² في عام 2024. البيانات سنوية، ومتاحة
لشبكة من المربعات طول ضلع كل منها كيلومتر واحد، وهي تقيس الضوء المرئي من الفضاء، لا عدد السكان ولا مستوى الدخل.

</div>

## Licence

- Tables, pictures and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Code in `scripts/` and `tests/`: MIT.

Details in [`LICENSE.md`](LICENSE.md). None of the source organisations has reviewed or endorsed this work.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25604604) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-night-lights) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-night-lights)

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=about)**

## More open data from Taza

- [Dubai from space](https://github.com/taza-ae/dubai-from-space): green and built-up area of the city by year,
  from satellite data
- [Dubai growth](https://github.com/taza-ae/dubai-growth): residents and building permits of every community, year
  by year
- [Dubai's coastline](https://github.com/taza-ae/dubai-coastline): the shoreline year by year since 1984 and the
  land each island added
- [The coast Dubai built](https://github.com/taza-ae/dubai-reclaimed-story): a scroll story of the shore changing
  since 1984, with charts and a film to reuse
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

To see what homes in the lit-up parts of the city sell and rent for, open the [map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-night-lights&utm_content=readme).
