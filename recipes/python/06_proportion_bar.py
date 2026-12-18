"""天井付近の正答率: SD つきの棒グラフ。値を棒の中に書く。

データ: data/binary_trials.csv  (participant, condition, trial, correct 0/1)。

- まず参加者 × 条件ごとに 1 つの割合に集計する。単位は試行ではなく参加者である。
- 100% 付近では CI が線より細くなることが多いので、代わりに参加者間の SD を描く
  （キャプションにその旨を書く）。100% を超える部分は黙って切らずに、
  表示させる（clip_on=False）。
- 割合は棒の中に回転させて書き、塗りに応じて黒または白にする。
"""
import pandas as pd
from matplotlib.ticker import PercentFormatter

import figstyle as fs

ORDER = ["A", "B", "C"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "binary_trials.csv")
    per = df.groupby(["participant", "condition"])["correct"].mean().mul(100).reset_index()
    s = per.groupby("condition")["correct"].agg(["mean", "std"]).loc[ORDER]
    pal = fs.palette("seq3_green")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.6, 2.0))
    fs.grid_y(ax)
    for i, (c, col) in enumerate(zip(ORDER, pal)):
        m, sd = s.loc[c]
        ax.bar(i, m, width=0.7, color=col, edgecolor="black", lw=0.5)
        ax.errorbar(i, m, yerr=sd, color="black", elinewidth=0.6, capsize=1.5, capthick=0.6,
                    clip_on=False)
        ax.text(i, m / 2, f"{m:.1f}%", rotation=90, ha="center", va="center",
                fontsize=fs.BASE_PT - 1, color=fs.text_color_on(col))
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_xticks(range(len(ORDER)), fs.tick_labels(ORDER, lang, wrap=True))
    ax.set_ylabel(fs.t("accuracy", lang))
    fig.tight_layout()
    fs.save(fig, "06_proportion_bar", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
