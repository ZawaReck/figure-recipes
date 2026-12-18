"""Grouped bars with within-participant 95 % CIs for a two-factor design.

Data: data/two_factor_within.csv  (participant, factor_a, factor_b, value).

- Colour hue encodes one factor; the other factor is on the x axis.
- Error bars are Cousineau-Morey within-participant CIs: the participants'
  overall level is removed, which is what a within-participant test compares.
  Say which interval you drew in the caption (CI vs SD vs SE).
- Bars start at zero. If zero is not meaningful for the measure, use the
  interaction plot (04) instead of bars.
"""
import numpy as np
import pandas as pd

import figstyle as fs

A = ["low", "mid", "high"]
B = ["X", "Y"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "two_factor_within.csv")
    s = fs.within_ci(df, "participant", ["factor_a", "factor_b"], "value")
    pal = fs.palette("contrast2")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 2.0))
    fs.grid_y(ax)
    w = 0.38
    for j, (b, col) in enumerate(zip(B, pal)):
        d = s[s.factor_b == b].set_index("factor_a").loc[A]
        x = np.arange(len(A)) + (j - 0.5) * w
        ax.bar(x, d["mean"], width=w, color=fs.opaque_over_white(col, 0.85), edgecolor="black",
               lw=0.5, label=fs.t(b, lang))
        ax.errorbar(x, d["mean"], yerr=d["half"], fmt="none", ecolor="black", elinewidth=0.6,
                    capsize=1.5, capthick=0.6)
    ax.set_xticks(range(len(A)), [fs.t(a, lang) for a in A])
    ax.set_xlabel(fs.t("factor_a", lang))
    ax.set_ylabel(fs.t("value", lang))
    ax.set_ylim(0, None)
    ax.legend(title=fs.t("factor_b", lang), loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2,
              handlelength=1, columnspacing=1, title_fontsize=fs.BASE_PT - 0.5, alignment="left")
    fig.tight_layout()
    fs.save(fig, "03_bar_ci_two_factor", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
