"""Correlation matrix as a heat map (lower triangle).

Data: data/multi_measure.csv  (participant, m1 ... m6) - wide format.

- A diverging colour map centred on 0 with fixed limits -1..1, so the same
  colour always means the same r.
- Only the lower triangle: the upper one repeats it.
- Values are printed in the cells, in black or white depending on the fill.
- The colour map (RdBu-like, blue-white-red) is CVD-safe; rainbow maps
  (jet) are not, and they also invent boundaries.
"""
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

import figstyle as fs


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "multi_measure.csv").drop(columns="participant")
    r = df.corr().values
    k = r.shape[0]
    cmap = LinearSegmentedColormap.from_list("div", ["#2166AC", "#F7F7F7", "#B2182B"])
    mask = np.triu(np.ones_like(r, dtype=bool), 1)
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.75, 2.3))
    im = ax.imshow(np.ma.array(r, mask=mask), cmap=cmap, vmin=-1, vmax=1)
    for i in range(k):
        for j in range(i + 1):
            col = cmap((r[i, j] + 1) / 2)
            ax.text(j, i, f"{r[i, j]:.2f}".replace("0.", ".").replace("1.00", "1"),
                    ha="center", va="center", fontsize=fs.BASE_PT - 1.5, color=fs.text_color_on(col))
    labels = [fs.t(c, lang) for c in df.columns]
    ax.set_xticks(range(k), labels, rotation=45, ha="right")
    ax.set_yticks(range(k), labels)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.03, ticks=[-1, -0.5, 0, 0.5, 1])
    cb.outline.set_linewidth(0.4)
    cb.set_label(fs.t("corr_r", lang))
    fig.tight_layout()
    fs.save(fig, "13_heatmap_corr", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
