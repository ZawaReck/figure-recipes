"""Interaction plot: means and within-participant CIs, one line per level.

Data: data/two_factor_within.csv  (participant, factor_a, factor_b, value).

- Use when the question is whether the effect of one factor depends on the
  other: non-parallel lines are the interaction.
- The y axis does not need to start at zero (no bars).
- Lines are dodged a little so the error bars do not hide each other.
- Different markers (circle / square) keep the levels apart in greyscale.
"""
import numpy as np
import pandas as pd

import figstyle as fs

A = ["low", "mid", "high"]
B = ["X", "Y"]
MARKERS = ["o", "s"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "two_factor_within.csv")
    s = fs.within_ci(df, "participant", ["factor_a", "factor_b"], "value")
    pal = fs.palette("contrast2")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.75, 2.0))
    fs.grid_y(ax)
    for j, (b, col, m) in enumerate(zip(B, pal, MARKERS)):
        d = s[s.factor_b == b].set_index("factor_a").loc[A]
        x = np.arange(len(A)) + (j - 0.5) * 0.12
        ax.errorbar(x, d["mean"], yerr=d["half"], color=col, marker=m, ms=3.5, lw=1.0,
                    elinewidth=0.7, capsize=0, mfc="white" if j == 0 else col, mew=0.8,
                    label=fs.t(b, lang))
    ax.set_xticks(range(len(A)), [fs.t(a, lang) for a in A])
    ax.set_xlim(-0.4, len(A) - 0.6)
    ax.set_xlabel(fs.t("factor_a", lang))
    ax.set_ylabel(fs.t("value", lang))
    ax.legend(title=fs.t("factor_b", lang), loc="upper left", handlelength=1.6,
              title_fontsize=fs.BASE_PT - 0.5, alignment="left")
    fig.tight_layout()
    fs.save(fig, "04_interaction", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
