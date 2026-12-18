"""基準からの符号つき変化: 平均の点 +- SD と、ゼロの線。

データ: data/signed_change.csv  (participant, condition, delta)。

- ゼロから伸びる棒は「量」を表すように見えてしまう。符号つきの差には、区間つきの
  点のほうがわかりやすい。
- ゼロは破線の参照線にし、負の側も省略せずに見せる。
- 個々の値は平均の横に淡く描く。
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
