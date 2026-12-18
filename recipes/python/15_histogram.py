"""Distribution of one measure per group: overlaid step histograms.

Data: data/between_groups.csv  (participant, group, time_ms).

- Step (outline) histograms overlap without hiding each other; filled ones do not.
- Shared bin edges, chosen once from all data, so the groups are comparable.
- Percent of the group on the y axis because the groups are of different size
  (density would work too, but its units, 1/ms, are hard to read).
- Line styles differ as well as colours.
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["G1", "G2", "G3"]
STYLES = ["-", (0, (4, 1.5)), (0, (1.2, 1.2))]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "between_groups.csv")
    ok = fs.palette("okabe_ito")
    pal = [ok[4], ok[0], ok[2]]
    edges = np.histogram_bin_edges(df.time_ms, bins="fd")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 1.8))
    fs.grid_y(ax)
    for g, col, ls in zip(ORDER, pal, STYLES):
        v = df.loc[df.group == g, "time_ms"]
        ax.hist(v, bins=edges, weights=np.full(len(v), 100 / len(v)), histtype="step",
                color=col, lw=1.2, ls=ls, label=f"{fs.t(g, lang)} (" + fs.t("n_eq", lang).format(
                    n=(df.group == g).sum()) + ")")
    ax.set_xlabel(fs.t("time_ms", lang))
    ax.set_ylabel(fs.t("share_group_pct", lang))
    ax.legend(loc="upper right")
    fig.tight_layout()
    fs.save(fig, "15_histogram", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
