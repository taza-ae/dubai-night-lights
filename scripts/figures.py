#!/usr/bin/env python3
"""Draw the charts and the animation from the tables and the cached rasters.

    python scripts/figures.py --cache cache --out . [--fonts folder] [--mp4 folder --ffmpeg path]

--fonts: a folder with Geist-Regular.ttf, Geist-Medium.ttf and Geist-Bold.ttf (SIL Open Font Licence); without it
the charts use DejaVu Sans. --mp4 also writes a square and a wide video of the animation for posts.

Charts come in a light and a dark version. The animation and the three-panel picture show the
rasters themselves (the cache); every chart is drawn from the CSV files in data/.
"""
import argparse
import csv
import glob
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "light": dict(surface="#ffffff", text="#191919", text2="#666666", grid="#e6e6e6",
                  s1="#257de0", s2="#f47230", s3="#00b894", band="#f3f3f3"),
    "dark": dict(surface="#191919", text="#efefef", text2="#9c9c9c", grid="#333333",
                 s1="#338ced", s2="#e76624", s3="#00a888", band="#222222"),
}
NIGHT = LinearSegmentedColormap.from_list(
    "night", ["#04060d", "#141b3a", "#5a3a22", "#d98a12", "#ffd978", "#ffffff"])
CREDIT = "Source: Taza (https://taza.ae), dubai-night-lights"


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def style(ax, t):
    ax.set_facecolor(t["surface"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(t["grid"])
    ax.tick_params(colors=t["text2"], length=0, labelsize=11)
    ax.yaxis.grid(True, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


def finish(fig, t, title, subtitle, note, path):
    fig.text(0.06, 0.955, title, color=t["text"], fontsize=17, fontweight="bold", ha="left", va="top")
    fig.text(0.06, 0.895, subtitle, color=t["text2"], fontsize=11.5, ha="left", va="top")
    fig.text(0.06, 0.055, note, color=t["text2"], fontsize=9.5, ha="left", va="bottom")
    fig.text(0.06, 0.02, CREDIT, color=t["text2"], fontsize=9.5, ha="left", va="bottom")
    fig.savefig(path, dpi=160, facecolor=t["surface"])
    plt.close(fig)


def chart_viirs(out, name, t):
    rows = read_csv(os.path.join(out, "data/viirs_by_year.csv"))
    years = [int(x["year"]) for x in rows]
    parts = [("sum_built_by_2000", "Squares built up by 2000", t["s1"]),
             ("sum_built_2000_2020", "Squares built up 2000 to 2020", t["s2"]),
             ("sum_open", "Everything else: roads, ports, airports, sites, desert", t["s3"])]
    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.07, 0.16, 0.90, 0.57])
    style(ax, t)
    bottom = np.zeros(len(rows))
    for key, label, colour in parts:
        v = np.array([float(x[key]) for x in rows]) / 1000.0
        ax.bar(years, v, 0.72, bottom=bottom, color=colour, label=label, edgecolor=t["surface"], linewidth=1.6)
        bottom += v
    for i in (1, len(rows) - 1):
        ax.text(years[i], bottom[i] + 1.2, "%.1f" % bottom[i], ha="center", va="bottom", color=t["text"], fontsize=11)
    ax.text(years[0], bottom[0] + 1.2, "Apr to Dec\nonly", ha="center", va="bottom", color=t["text2"], fontsize=9)
    ax.set_xticks(years)
    ax.set_ylim(0, max(bottom) * 1.16)
    ax.set_ylabel("thousand nW/cm²/sr × km²", color=t["text2"], fontsize=10.5)
    leg = ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.22), ncol=3, frameon=False, fontsize=10,
                    handlelength=1.0, columnspacing=1.4)
    for txt in leg.get_texts():
        txt.set_color(t["text"])
    finish(fig, t, "Light measured over Dubai's land, %d to %d" % (years[0], years[-1]),
           "Sum of lights from the VIIRS satellite sensor, by when the ground was built up",
           "VIIRS annual night lights (EOG VNL V2) through OpenLandMap and WorldPop; built-up classes from GHSL.",
           os.path.join(out, "img", name))


def chart_glow(out, name, t):
    rows = read_csv(os.path.join(out, "data/harmonized_by_year.csv"))
    years = np.array([int(x["year"]) for x in rows])
    lit = np.array([float(x["lit_km2"]) for x in rows])
    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.07, 0.16, 0.90, 0.63])
    style(ax, t)
    spans, start = [], 0
    for i in range(1, len(rows) + 1):
        if i == len(rows) or rows[i]["satellite"] != rows[start]["satellite"]:
            spans.append((rows[start]["satellite"], years[start], years[i - 1]))
            start = i
    top = lit.max() * 1.18
    for k, (sat, a, b) in enumerate(spans):
        if k % 2 == 0:
            ax.axvspan(a - 0.5, b + 0.5, color=t["band"], zorder=0)
        ax.text((a + b) / 2.0, top * 0.965, "VIIRS" if sat == "Suomi NPP" else sat, ha="center", va="top",
                color=t["text2"], fontsize=9.5)
    ax.plot(years, lit, color=t["s1"], linewidth=2.2, marker="o", markersize=5.5,
            markerfacecolor=t["s1"], markeredgecolor=t["surface"], markeredgewidth=1.2)
    for i in (0, len(rows) - 1):
        ax.annotate("{:,.0f} km²".format(lit[i]), (years[i], lit[i]), textcoords="offset points",
                    xytext=(0, 11), ha="center", color=t["text"], fontsize=11)
    ax.set_xlim(years[0] - 1.6, years[-1] + 1.4)
    ax.set_ylim(0, top)
    ax.set_ylabel("km² of land", color=t["text2"], fontsize=10.5)
    finish(fig, t, "Land under the city's glow, 1992 to 2024",
           "Land in the Dubai region at 30 or more on the 0 to 63 DMSP scale. Bands: the satellite behind each year",
           "Harmonised DMSP and VIIRS night lights (Li, Zhou, Zhao and Zhao, figshare). An index of growth, not lit ground.",
           os.path.join(out, "img", name))


def chart_built(out, name, t):
    rows = read_csv(os.path.join(out, "data/lights_vs_built.csv"))
    ep = [int(x["epoch"]) for x in rows]
    built = np.array([float(x["built_km2"]) for x in rows])
    lit = np.array([float(x["lit_km2"]) for x in rows])
    fig = plt.figure(figsize=(10, 5.2))
    ax = fig.add_axes([0.07, 0.17, 0.76, 0.61])
    style(ax, t)
    for v, label, colour in ((lit, "Land under glow", t["s1"]), (built, "Ground under roofs", t["s2"])):
        idx = 100 * v / v[0]
        ax.plot(ep, idx, color=colour, linewidth=2.2, marker="o", markersize=6,
                markerfacecolor=colour, markeredgecolor=t["surface"], markeredgewidth=1.2)
        ax.text(ep[-1] + 0.5, idx[-1], "%s\n%d" % (label, round(idx[-1])), color=t["text"], fontsize=10.5, va="center")
    ax.set_xticks(ep)
    ax.set_xlim(ep[0] - 1, ep[-1] + 1)
    ax.set_ylim(80, 320)
    ax.set_ylabel("1995 = 100", color=t["text2"], fontsize=10.5)
    finish(fig, t, "The glow spread faster than the roofs",
           "Land under glow (30 or more on the DMSP scale) and built-up surface (GHSL), Dubai region, 1995 = 100",
           "Built-up surface from taza-ae/dubai-from-space; only its 2000 epoch is observed, the others are interpolated.",
           os.path.join(out, "img", name))


def load(path, scale=1.0):
    with rasterio.open(path) as ds:
        a = ds.read(1).astype("f8")
        if ds.nodata is not None:
            a[a == ds.nodata] = 0
    return a * scale


def font(size, bold=False):
    path = font_manager.findfont(font_manager.FontProperties(family=plt.rcParams["font.family"][0],
                                                             weight="bold" if bold else "normal"))
    return ImageFont.truetype(path, size)


def use_fonts(folder):
    """Charts and frames in one typeface; DejaVu Sans when no folder is given."""
    plt.rcParams["font.family"] = ["DejaVu Sans"]
    if folder:
        for f in glob.glob(os.path.join(folder, "Geist-*.ttf")):
            font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = ["Geist", "DejaVu Sans"]


def frame_image(a, vmax, zoom, gamma=1.0):
    x = np.clip(a / vmax, 0, 1) ** gamma
    rgb = (NIGHT(x)[:, :, :3] * 255).astype("uint8")
    im = Image.fromarray(rgb)
    return im.resize((im.width * zoom, im.height * zoom), Image.BICUBIC)


def animation(cache, out, mp4=None, ffmpeg="ffmpeg", title=None):
    """One frame a year, a short blend between years and a fade back to the start, so the loop has no jump."""
    files = sorted(glob.glob(os.path.join(cache, "harmonized_[0-9][0-9][0-9][0-9].tif")))
    years = [int(re.search(r"(\d{4})\.tif$", f).group(1)) for f in files]
    rows = {int(x["year"]): x for x in read_csv(os.path.join(out, "data/harmonized_by_year.csv"))}
    lit = {y: float(rows[y]["lit_km2"]) for y in years}
    maps = [frame_image(load(f), 63.0, 6, gamma=2.3) for f in files]
    w, h = maps[0].size
    big, small, tiny = font(54, True), font(19), font(14)
    top = max(lit.values())

    def frame(im, y, pos):
        c = Image.new("RGB", (w, h + 92), "#04060d")
        c.paste(im, (0, 0))
        d = ImageDraw.Draw(c)
        d.text((22, h + 58), str(y), fill="#ffffff", font=big, anchor="ls")
        d.text((190, h + 34), "Dubai and its neighbours at night", fill="#efefef", font=small, anchor="ls")
        d.text((190, h + 57), "Dubai land under glow: {:,.0f} km²".format(lit[y]), fill="#ffd978", font=small, anchor="ls")
        d.text((22, h + 82), "Harmonised DMSP and VIIRS lights, 0 to 63 scale", fill="#8d8d8d", font=tiny, anchor="ls")
        d.text((w - 22, h + 82), "taza.ae", fill="#ffffff", font=font(19, True), anchor="rs")
        x0, x1, base = w - 220, w - 22, h + 58     # small bars: land under the glow, year by year
        step = (x1 - x0) / float(len(years))
        for k, yy in enumerate(years):
            x = x0 + k * step
            hgt = 44 * lit[yy] / top
            d.rectangle([x, base - hgt, x + step - 2, base], fill="#ffd978" if yy <= y else "#2a2f45")
        return c

    seq, durations = [], []
    for k, y in enumerate(years):
        seq.append(frame(maps[k], y, k))
        durations.append(1100 if k == 0 else 2400 if k == len(years) - 1 else 210)
        if k < len(years) - 1:
            seq.append(frame(Image.blend(maps[k], maps[k + 1], 0.5), y, k))
            durations.append(70)
    first, last = seq[0], seq[-1]
    for k in range(1, 8):
        seq.append(Image.blend(last, first, k / 8.0))
        durations.append(80)
    seq[0].save(os.path.join(out, "img", "dubai-lighting-up.webp"), save_all=True, append_images=seq[1:],
                duration=durations, loop=0, quality=72, method=4)
    # the GIF keeps whole years only, two thirds of the size, 64 colours
    keep = [k for k in range(len(seq)) if durations[k] != 70]
    g = [seq[k].resize((w * 2 // 3, (h + 92) * 2 // 3), Image.LANCZOS) for k in keep]
    pal = [f.quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE) for f in g]
    pal[0].save(os.path.join(out, "img", "dubai-lighting-up.gif"), save_all=True, append_images=pal[1:],
                duration=[max(durations[k], 90) for k in keep], loop=0, optimize=True)
    if mp4:
        video(seq, durations, mp4, ffmpeg, title)
    return years


def video(seq, durations, folder, ffmpeg, title=None, fps=30):
    """Wide 1280 x 720 and square 1080 x 1080 H.264 files for posts."""
    import subprocess
    os.makedirs(folder, exist_ok=True)
    for name, (vw, vh) in (("dubai-lighting-up-square.mp4", (1080, 1080)), ("dubai-lighting-up-wide.mp4", (1280, 720))):
        p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              "%dx%d" % (vw, vh), "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                              "-crf", "19", "-movflags", "+faststart", os.path.join(folder, name)], stdin=subprocess.PIPE)
        if title:                                   # a still opening card, then a short blend into the first year
            t = Image.open(title).convert("RGB")
            k = min(vw / float(t.width), vh / float(t.height))
            t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
            card = Image.new("RGB", (vw, vh), "#04060d")
            card.paste(t, ((vw - t.width) // 2, (vh - t.height) // 2))
            cards = [card] * int(1.6 * fps)
        for i, (im, ms) in enumerate(zip(seq, durations)):
            k = min(vw / float(im.width), vh / float(im.height))
            r = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
            c = Image.new("RGB", (vw, vh), "#04060d")
            c.paste(r, ((vw - r.width) // 2, (vh - r.height) // 2))
            if i == 0 and title:
                for x in cards + [Image.blend(card, c, q / 12.0) for q in range(1, 12)]:
                    p.stdin.write(x.tobytes())
            data = c.tobytes()
            for _ in range(max(1, round(ms * fps / 1000.0))):
                p.stdin.write(data)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed on " + name)


def panels(cache, out, years=(2013, 2017, 2021)):
    ims = []
    for y in years:
        a = load(os.path.join(cache, "viirs_olm_%d.tif" % y), 0.1)   # one copy for all panels
        a = np.log10(1.0 + a) / np.log10(1.0 + 300.0)
        ims.append(frame_image(a, 1.0, 2))
    w, h = ims[0].size
    gap = 10
    canvas = Image.new("RGB", (w * len(ims) + gap * (len(ims) - 1), h + 54), "#04060d")
    d = ImageDraw.Draw(canvas)
    for i, (im, y) in enumerate(zip(ims, years)):
        x = i * (w + gap)
        canvas.paste(im.crop((0, 0, w, h)), (x, 0))
        d.text((x + 14, 12), str(y), fill="#ffffff", font=font(30, True))
    d.text((14, h + 10), "VIIRS annual night lights over Dubai and its neighbours, radiance on a log scale "
           "(1 to 300 nW/cm²/sr).", fill="#bdbdbd", font=font(15))
    d.text((14, h + 31), "EOG VNL V2 through OpenLandMap, CC BY 4.0 · " + CREDIT, fill="#8a8a8a", font=font(13))
    canvas.save(os.path.join(out, "img", "viirs-%d-%d-%d.png" % tuple(years)), optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--out", default=".")
    ap.add_argument("--fonts")
    ap.add_argument("--mp4")
    ap.add_argument("--title", help="picture for the opening card of the videos")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    args = ap.parse_args()
    os.makedirs(os.path.join(args.out, "img"), exist_ok=True)
    use_fonts(args.fonts)
    for mode, t in THEMES.items():
        suffix = "" if mode == "light" else "-dark"
        chart_viirs(args.out, "viirs-by-year%s.png" % suffix, t)
        chart_glow(args.out, "glow-footprint%s.png" % suffix, t)
        chart_built(args.out, "glow-and-roofs%s.png" % suffix, t)
    animation(args.cache, args.out, args.mp4, args.ffmpeg, args.title)
    panels(args.cache, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
