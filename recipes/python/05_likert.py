"""Likert responses: diverging stacked bars centred on the neutral answer.

Data: data/likert.csv  (participant, condition, item, response 1-7).

Two variants are written:
- 05_likert_diverging: bars centred on the middle of the neutral category,
  disagreement to the left, agreement to the right. Best for comparing the
  balance of opinion across rows.
- 05_likert_stacked: plain 100 % stacked bars, 1 on the left, 7 on the right.
  Easier to read off a single category's share.

Rules kept in both
- Every scale point is a level even if nobody chose it, so colours never shift
  between rows and the legend always shows all seven.
- Colours come from a diverging palette with a light grey neutral; the two
  ends are the darkest.
- Thin white separators instead of black outlines: seven outlined segments
  per row get busy.
- Legend in one row on top, with only the end points and the midpoint labelled.
"""
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

import figstyle as fs

ITEMS = ["Q1", "Q2", "Q3", "Q4", "Q5"]
CONDS = ["A", "B", "C"]
LEVELS = list(range(1, 8))


def shares(df):
    tab = (df.groupby(["item", "condition"])["response"].value_counts(normalize=True)
             .unstack(fill_value=0).reindex(columns=LEVELS, fill_value=0) * 100)
    return tab


def legend(fig, ax, pal, lang):
    lab = {1: fs.t("likert_1", lang), 4: fs.t("likert_4", lang), 7: fs.t("likert_7", lang)}
    handles = [Patch(facecolor=c, edgecolor="0.6", lw=0.3, label=lab.get(v, str(v)))
               for v, c in zip(LEVELS, pal)]
    ax.legend(handles=handles, ncol=7, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              handlelength=0.9, handletextpad=0.3, columnspacing=0.7,
              fontsize=fs.BASE_PT - 1)


def draw(lang, centred):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "likert.csv")
    tab = shares(df)
    pal = fs.palette("likert7")
    rows = [(i, c) for i in ITEMS for c in CONDS]
    # one gap between items; first item on top
    ypos, y = [], 0.0
    for k, (i, c) in enumerate(rows):
        if k and c == CONDS[0]:
            y += 0.6
        ypos.append(y)
        y += 1
    ypos = np.array(ypos)
    fig, ax = fs.plt.subplots(figsize=(fs.FULL_W * 0.75, 3.4))
    for yy, (i, c) in zip(ypos, rows):
        v = tab.loc[(i, c)].values
        left = -(v[:3].sum() + v[3] / 2) if centred else 0.0
        for val, col in zip(v, pal):
            ax.barh(yy, val, left=left, height=0.78, color=col, edgecolor="white", lw=0.4)
            if val >= 9:
                ax.text(left + val / 2, yy, f"{val:.0f}", ha="center", va="center",
                        fontsize=fs.BASE_PT - 1.5, color=fs.text_color_on(col))
            left += val
    ax.set_yticks(ypos, [fs.t(c, lang) for _, c in rows], fontsize=fs.BASE_PT - 1)
    for i in ITEMS:   # item label once per block, left of the condition labels
        yy = ypos[[k for k, r in enumerate(rows) if r[0] == i]].mean()
        ax.annotate(fs.t(i, lang), xy=(0, yy), xycoords=("axes fraction", "data"),
                    xytext=(-40 if lang == "en" else -34, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=fs.BASE_PT)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    if centred:
        ax.axvline(0, color="black", lw=0.5)
        ax.set_xlim(-100, 100)
        ax.set_xticks(range(-100, 101, 25), [str(abs(v)) for v in range(-100, 101, 25)])
    else:
        ax.set_xlim(0, 100)
    ax.xaxis.grid(True, color="0.85", lw=0.4)
    ax.set_axisbelow(True)
    ax.set_xlabel(fs.t("share_pct", lang))
    legend(fig, ax, pal, lang)
    fig.tight_layout()
    fs.save(fig, "05_likert_diverging" if centred else "05_likert_stacked", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang, centred=True)
        draw(lang, centred=False)
