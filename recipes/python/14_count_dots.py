"""小さな整数のカウント: 同値の点を横に広げたドットストリップ。

データ: data/counts.csv  (participant, condition, count)。

- カウントは取りうる値が少なく、多くの点が同値になる。ランダムなジッターでは点が
  縦に動いたり、予測できない形で重なったりする。ここでは同値の点を中央ぞろえの
  決まったパターンで水平に広げ、縦には決して動かさない（2.1 の位置の点は、
  ありえない値を示唆してしまう）。
- 短い黒線が中央値、白い菱形が平均を示す。
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["A", "B", "C"]
STEP = 0.07


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "counts.csv")
    pal = fs.palette("cat4")[1:]
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.6, 2.1))
    fs.grid_y(ax)
    for i, (c, col) in enumerate(zip(ORDER, pal)):
        d = df[df.condition == c].copy()
        d["k"] = d.groupby("count").cumcount()
        d["n"] = d.groupby("count")["count"].transform("size")
        x = i + (d["k"] - (d["n"] - 1) / 2) * STEP
        ax.scatter(x, d["count"], s=8, color=col, edgecolor="black", linewidth=0.3, zorder=3)
        ax.plot([i - 0.3, i + 0.3], [d["count"].median()] * 2, color="black", lw=1.2, zorder=2)
        ax.scatter(i + 0.38, d["count"].mean(), marker="D", s=12, color="white", edgecolor="black",
                   lw=0.6, zorder=4)
    ax.set_ylim(-0.6, None)                  # ゼロが軸線の下に隠れないように
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_xticks(range(len(ORDER)), fs.tick_labels(ORDER, lang, wrap=True))
    ax.set_ylabel(fs.t("count", lang))
    fig.tight_layout()
    fs.save(fig, "14_count_dots", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
