"""Signed change from a reference: mean point +- SD, with a line at zero.

Data: data/signed_change.csv  (participant, condition, delta).

- A bar from zero would suggest a quantity of "amount"; for a signed
  difference a point with an interval is clearer.
- Zero is a dashed reference line, and the negative side is shown in full.
- Individual values are drawn faintly beside the mean.
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["B", "C", "D"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "signed_change.csv")
    pal = fs.palette("cat4")[1:]
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.6, 2.0))
    fs.grid_y(ax)
    ax.axhline(0, color="black", lw=0.6, ls=(0, (3, 2)), zorder=1)
    rng = np.random.default_rng(3)
    for i, (c, col) in enumerate(zip(ORDER, pal)):
        d = df.loc[df.condition == c, "delta"]
        ax.scatter(i - 0.18 + rng.uniform(-0.05, 0.05, len(d)), d, s=5,
                   color=fs.opaque_over_white(col, 0.6), lw=0, zorder=2)
        ax.errorbar(i + 0.08, d.mean(), yerr=d.std(), fmt="o", ms=4.5, color=col, mec="black",
                    mew=0.5, ecolor="black", elinewidth=0.7, capsize=0, zorder=3)
    lim = np.ceil(df.delta.abs().max())
    ax.set_ylim(-lim, lim)
    ax.set_xticks(range(len(ORDER)), fs.tick_labels(ORDER, lang, wrap=True))
    ax.set_xlim(-0.6, len(ORDER) - 0.4)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel(fs.t("delta", lang))
    fig.tight_layout()
    fs.save(fig, "12_signed_dot", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
