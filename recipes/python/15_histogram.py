"""群ごとの 1 指標の分布: 重ねたステップ型ヒストグラム。

データ: data/between_groups.csv  (participant, group, time_ms)。

- ステップ型（輪郭のみ）のヒストグラムは重ねても互いを隠さない。塗りつぶし型は隠す。
- ビンの境界は全データから一度だけ決めて共有し、群どうしを比較できるようにする。
- 群の大きさが異なるので、y 軸は群内の割合（%）にする（密度でもよいが、その単位
  1/ms は読み取りにくい）。
- 色だけでなく線種も変える。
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
