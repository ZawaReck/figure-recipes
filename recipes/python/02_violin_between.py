"""独立した群のバイオリン + 箱 + 点。対数軸で描く。

データ: data/between_groups.csv  (participant, group, time_ms) - 1 参加者 1 行。
群の大きさは不ぞろいで、値は右に歪んでいる。

- 歪んだ正の値（持続時間、反応時間）は対数軸で描く。軸の変換は分析で使った
  変換と同じにする。
- 点の間に線は引かない。群ごとに別の人だから。
- 群の大きさが異なるので、各群の下に n を書く。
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
    pal = [pal[4], pal[0], pal[2]]          # 青、橙、緑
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
