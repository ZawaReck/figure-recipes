"""順位データ: 各選択肢を各順位に置いた参加者の数。

データ: data/ranking.csv  (participant, option, rank 1 = best)。各参加者の順位は
1..k の順列でなければならない。そうでない行は警告を出して除く。

- 横向きの積み上げ棒。1 位が左、選択肢ごとに 1 本。
- 選択肢は平均順位で並べ、最良を一番上に。
- 発散型パレット（良 = 緑、悪 = 茶）は色相と明度の両方で読める。
"""
import warnings

import pandas as pd
from matplotlib.patches import Patch

import figstyle as fs


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "ranking.csv")
    k = df.option.nunique()
    bad = df.groupby("participant")["rank"].apply(lambda r: sorted(r) != list(range(1, k + 1)))
    if bad.any():
        warnings.warn(f"dropping participants whose ranks are not a permutation: {list(bad[bad].index)}")
        df = df[~df.participant.isin(bad[bad].index)]
    tab = df.groupby(["option", "rank"]).size().unstack(fill_value=0).reindex(columns=range(1, k + 1), fill_value=0)
    order = df.groupby("option")["rank"].mean().sort_values().index
    tab = tab.loc[order]
    pal = fs.palette("rank4")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 1.6))
    for y, (opt, row) in enumerate(tab.iterrows()):
        left = 0
        for r, (v, col) in enumerate(zip(row.values, pal), start=1):
            ax.barh(y, v, left=left, color=col, edgecolor="black", lw=0.4, height=0.7)
            if v:
                ax.text(left + v / 2, y, str(v), ha="center", va="center",
                        fontsize=fs.BASE_PT - 1, color=fs.text_color_on(col))
            left += v
    ax.set_yticks(range(len(tab)), [fs.t(o, lang) for o in tab.index])
    ax.invert_yaxis()
    ax.set_xlim(0, tab.sum(axis=1).max())
    ax.xaxis.get_major_locator().set_params(integer=True)
    ax.set_xlabel(fs.t("n_participants", lang))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Patch(facecolor=c, edgecolor="black", lw=0.4, label=fs.t(f"rank_{r}", lang))
                       for r, c in zip(range(1, k + 1), pal)],
              ncol=k, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1, columnspacing=1)
    fig.tight_layout()
    fs.save(fig, "10_ranking", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
