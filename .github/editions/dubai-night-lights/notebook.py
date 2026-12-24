# %% [markdown]
# # Dubai night lights: starter notebook
#
# How bright Dubai is at night, from satellites, made by [Taza](https://taza.ae/). This notebook charts the light by year,
# draws the long index with its satellites, sets light against roofs and maps the 1 km grid.
#
# GitHub: [taza-ae/dubai-night-lights](https://github.com/taza-ae/dubai-night-lights) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-night-lights/v1.1.0/"
CREDIT = "Source: Taza (https://taza.ae), dubai-night-lights"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.figsize": (11, 5)})


def path(name, folder="data/"):
    """Find a file of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RELEASE + folder + name


def done(fig, title, ylabel=None):
    ax = fig.axes[0]
    ax.set_title(title, loc="left", fontweight="bold")
    if ylabel:
        ax.set_ylabel(ylabel)
    fig.text(0.01, 0.005, CREDIT, fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    plt.show()


# %% [markdown]
# ## Light over Dubai's land, by when the ground was built up
#
# VIIRS yearly composites. 2012 covers April to December only, so start from 2013.

# %%
v = pd.read_csv(path("viirs_by_year.csv"))
fig, ax = plt.subplots()
low = 0
for col, colour, label in (("sum_built_by_2000", "#257de0", "built up by 2000"),
                           ("sum_built_2000_2020", "#f47230", "built up 2000 to 2020"),
                           ("sum_open", "#00b894", "everything else")):
    ax.bar(v.year, v[col] / 1000, bottom=low, color=colour, label=label, edgecolor="white")
    low = low + v[col] / 1000
ax.legend(frameon=False, ncol=3)
done(fig, "Light measured over Dubai's land", "thousand nW/cm²/sr × km²")
a, b = (v.set_index("year").sum_of_lights[y] for y in (2013, v.year.max()))
print(f"{v.year.max()} against 2013: {100 * (b / a - 1):+.0f}%")

# %% [markdown]
# ## The long index, 1992 on
#
# Several satellites, brought onto one scale of 0 to 63 by Li et al. Read decades, not single years.

# %%
h = pd.read_csv(path("harmonized_by_year.csv"))
fig, ax = plt.subplots()
ax.plot(h.year, h.lit_km2, color="#bbbbbb", lw=1.5, zorder=1)
for sat, g in h.groupby("satellite", sort=False):
    ax.scatter(g.year, g.lit_km2, label=sat, zorder=2)
ax.set_ylim(0)
ax.legend(frameon=False, title="satellite")
done(fig, "Land under the city's glow (30 or more on the DMSP scale)", "km²")

# %% [markdown]
# ## Light against roofs

# %%
b = pd.read_csv(path("lights_vs_built.csv")).set_index("epoch")
idx = 100 * b[["lit_km2", "built_km2"]] / b[["lit_km2", "built_km2"]].iloc[0]
fig, ax = plt.subplots()
ax.plot(idx.index, idx.lit_km2, marker="o", color="#257de0", label="land under glow")
ax.plot(idx.index, idx.built_km2, marker="o", color="#f47230", label="ground under roofs")
ax.legend(frameon=False)
done(fig, "The glow spread faster than the roofs", "1995 = 100")

# %% [markdown]
# ## The 1 km grid

# %%
cells = pd.read_csv(path("cells.csv", "data/grid/"))
grid = pd.read_csv(path("viirs_radiance_by_year.csv", "data/grid/"))
m = cells.merge(grid, on="cell")
fig, ax = plt.subplots(figsize=(9, 8))
s = ax.scatter(m.lon, m.lat, c=m["2024"].clip(upper=150), s=9, marker="s", cmap="inferno")
fig.colorbar(s, label="nW/cm²/sr, capped at 150", shrink=0.7)
ax.set_aspect(1.1)
done(fig, "Light in 2024 by square of 1 km")

# %% [markdown]
# Night lights show light seen from space after midnight. They do not measure population or income.
# Method and tests: `METHOD.md` in this dataset.
