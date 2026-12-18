"""Violin + box + points for independent groups, on a log axis.

Data: data/between_groups.csv  (participant, group, time_ms) - one row per
participant, groups of unequal size, right-skewed values.

- Skewed positive values (durations, response times) are drawn on a log axis;
  the same transform you used in the analysis should be the one on the axis.
- No lines between points: the groups are different people.
- n is written under each group because group sizes differ.
"""
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, NullLocator, ScalarFormatter

import figstyle as fs

ORDER = ["G1", "G2", "G3"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "between_groups.csv")
    pal = fs.palette("okabe_ito", 8)
    pal = [pal[4], pal[0], pal[2]]          # blue, orange, green
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 2.0))
    fs.grid_y(ax)
    data = [np.log10(df.loc[df.group == g, "time_ms"]) for g in ORDER]
    vp = ax.violinplot(data, positions=range(3), widths=0.75, showextrema=False)
    for body, col in zip(vp["bodies"], pal):
        body.set_facecolor(fs.opaque_over_white(col, 0.35))
        body.set_edgecolor("none")
        body.set_alpha(1)
    ax.boxplot(data, positions=range(3), widths=0.14, showfliers=False, patch_artist=True,
               boxprops=dict(facecolor="white", lw=0.6), medianprops=dict(color="black", lw=1),
               whiskerprops=dict(lw=0.6), capprops=dict(lw=0))
    rng = np.random.default_rng(2)
    for i, (d, col) in enumerate(zip(data, pal)):
        ax.scatter(i + 0.22 + rng.uniform(-0.04, 0.04, len(d)), d, s=5, color=col,
                   edgecolor="black", linewidth=0.25, zorder=3)
    ticks = [300, 500, 700, 1000, 1500]
    ax.yaxis.set_major_locator(FixedLocator(np.log10(ticks)))
    ax.set_yticklabels([str(t) for t in ticks])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_xticks(range(3), [f"{fs.t(g, lang)}\n" + fs.t("n_eq", lang).format(n=(df.group == g).sum())
                             for g in ORDER])
    ax.set_ylabel(fs.t("time_ms", lang))
    fig.tight_layout()
    fs.save(fig, "02_violin_between", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
