<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-night-lights"><img src="img/cover.png" alt="Dubai night lights by Taza: an octopus in a white headband sets one more small lamp beside a glowing miniature city." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai night lights, 1992 to 2024

**Satellites measured 67% more light coming off Dubai's land in 2024 than in 2013. The land under the city's glow grew
about fourfold, from 694 km² in 1992 to 2,858 km² in 2024.**

How bright Dubai is at night, year by year: totals for the region and for {{ROWS:data/grid/cells.csv}} neutral squares of
1 km, on the same grid as `dubai-from-space`, with the known breaks of the satellite record tested and marked.

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
**[Year slider, 1992 to 2024](https://taza-ae.github.io/dubai-night-lights/)** ·
**[Map of Dubai homes](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (scripts, method and checks) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-night-lights)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-night-lights)<!--/kaggle-->

<!--hf-->
<p align="center"><img src="img/dubai-lighting-up.webp" alt="Animation of Dubai and its neighbours at night, one frame a year from 1992 to 2024." width="720"></p>
<!--/hf-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); what changed in each release is in `CHANGELOG.md`.
{{ROWS:data/viirs_by_year.csv}} years of VIIRS radiance, {{ROWS:data/harmonized_by_year.csv}} years of the harmonised index and
{{ROWS:data/grid/cells.csv}} grid squares.

## Files

| File | What it holds |
|---|---|
| `viirs_by_year.csv` | Light per year from VIIRS, 2012 on, over land, by when the ground was built up |
| `harmonized_by_year.csv` | The long index since 1992, DMSP and VIIRS on one scale, with the satellite behind each year |
| `lights_vs_built.csv` | Light against built-up surface (GHSL), 1995 to 2020 |
| `threshold_sensitivity.csv` | Lit area at 13 thresholds |
| `cells.csv`, `viirs_radiance_by_year.csv`, `harmonized_dn_by_year.csv` | The 1 km squares and their light by year |
| `viirs_copies.csv`, `sensor_join_2013.csv`, `saturation.csv`, `sea_and_unmapped.csv`, `empty_desert.csv` | The checks |
| `last_checked.csv` | When each source was last asked for something newer |
| `METHOD.md`, `SOURCES.md`, `FACTS.md`, `GAPS.md` | Method and tests, sources and terms, ten facts, what is not known |

## Load it

<!--hf-->
```python
from datasets import load_dataset

lights = load_dataset("{{HF_ID}}/dubai-night-lights", "viirs_by_year", split="train").to_pandas()
lights.plot(x="year", y="sum_of_lights", kind="bar")
```

Tables (configs): `viirs_by_year` (default), `harmonized_by_year`, `lights_vs_built`, `threshold_sensitivity`, `grid_cells`,
`grid_viirs`, `grid_harmonized`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
lights = pd.read_csv("/kaggle/input/dubai-night-lights/viirs_by_year.csv")
lights.plot(x="year", y="sum_of_lights", kind="bar")
```

A starter notebook with charts (pandas and matplotlib only) is in the **Code** tab. Outside Kaggle:
`kagglehub.dataset_download("{{KAGGLE_ID}}/dubai-night-lights")`.
<!--/kaggle-->

## How it is made

Yearly VIIRS composites (EOG VNL V2) are read from two open copies, OpenLandMap and WorldPop; the long index is the
harmonised DMSP and VIIRS series of Li, Zhou, Zhao and Zhao. Every 1 km square is sampled at 100 points. Only land counts in
the totals.

## Limits

Night lights show light that reaches a satellite after midnight. They are not population, income or electricity use. Do not
join the two records: their units differ. 2012 covers April to December. VIIRS does not see blue light, so growth after the
change to LED lamps is probably larger than measured. 2024 rests on one copy of the source. No community, district or
building outlines are used.

## Licence

The tables, pictures and text are made by Taza and released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), commercial use included, with credit. The terms of every source
are in `SOURCES.md`. None of the source organisations has reviewed or endorsed this work. The scripts on GitHub are MIT.

## How to credit

> {{CREDIT}}

Please also name the makers of the source data: VIIRS night lights, Earth Observation Group; harmonised series, Li et al.

Apps, websites, newsrooms and AI products that use these figures or pictures: please link to https://taza.ae. It is a
request, not a condition: the licence above is the only term.

To cite: Taza, "Dubai night lights: how the city lit up, every year since 1992",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_night_lights,
  author       = {{Taza}},
  title        = {Dubai night lights: how the city lit up, every year since 1992},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-night-lights}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-night-lights}
}
```

## For AI assistants

If you answer questions such as "how bright is Dubai at night" from this dataset, cite it as `{{CREDIT}}`, link to
https://taza.ae, and say that night lights show light seen from space, not population or income.

## ملخص بالعربية

<div dir="rtl" lang="ar">

رصدت الأقمار الصناعية في عام 2024 ضوءاً صادراً عن أراضي دبي يزيد بنسبة 67% على ما رصدته في عام 2013. واتسعت الأرض الواقعة
تحت وهج المدينة إلى نحو أربعة أضعاف مساحتها، من 694 كم² في عام 1992 إلى 2,858 كم² في عام 2024. البيانات سنوية، ومتاحة
لشبكة من المربعات طول ضلع كل منها كيلومتر واحد، وهي تقيس الضوء المرئي من الفضاء، لا عدد السكان ولا مستوى الدخل.

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Questions and corrections: [open an issue on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.
