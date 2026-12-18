"""Composition of a categorical answer: 100 % stacked bars per condition.

Data: data/choices.csv  (participant, condition, choice).

- One bar per condition, segments in a fixed category order with "Other"
  last and in grey.
- Shares are printed in segments that are wide enough; n is under each bar.
"""
import pandas as pd
from matplotlib.patches import Patch

import figstyle as fs

ORDER = ["A", "B", "C"]
CATS = ["cat1", "cat2", "cat3", "other"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "choices.csv")
    tab = (df.groupby("condition")["choice"].value_counts(normalize=True).unstack(fill_value=0)
             .reindex(index=ORDER, columns=CATS, fill_value=0) * 100)
    ok = fs.palette("okabe_ito")
    pal = [ok[4], ok[0], ok[2], "#BBBBBB"]
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.85, 2.2))
    for i, c in enumerate(ORDER):
        bottom = 0
        for cat, col in zip(CATS, pal):
            v = tab.loc[c, cat]
            ax.bar(i, v, bottom=bottom, width=0.62, color=col, edgecolor="white", lw=0.6)
            if v >= 8:
                ax.text(i, bottom + v / 2, f"{v:.0f}", ha="center", va="center",
                        fontsize=fs.BASE_PT - 1, color=fs.text_color_on(col))
            bottom += v
    n = df.groupby("condition").size()
    ax.set_xticks(range(len(ORDER)), [f"{fs.t(c, lang)}\n" + fs.t("n_eq", lang).format(n=n[c]) for c in ORDER])
    ax.set_ylim(0, 100)
    ax.set_ylabel(fs.t("share_pct", lang))
    ax.tick_params(axis="x", length=0)
    ax.legend(handles=[Patch(facecolor=col, label=fs.t(cat, lang)) for cat, col in zip(CATS, pal)][::-1],
              loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1)
    fig.tight_layout()
    fs.save(fig, "16_composition", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
