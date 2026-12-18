"""リッカート尺度の回答: 中立の回答を中心にした発散型の積み上げ棒グラフ。

データ: data/likert.csv  (participant, condition, item, response 1-7)。

2 種類を書き出す。
- 05_likert_diverging: 中立カテゴリの中央を中心にした棒。否定は左、肯定は右。
  行どうしで賛否のバランスを比べるのに最適。
- 05_likert_stacked: ふつうの 100% 積み上げ棒。1 が左、7 が右。
  1 つのカテゴリの割合を読み取りやすい。

両方で守っているルール
- 誰も選ばなかった尺度点も水準として残す。行の間で色がずれず、凡例には常に
  7 つすべてが出る。
- 色は中立が薄い灰色の発散型パレットから取り、両端がもっとも濃い。
- 黒い枠線ではなく細い白の区切り線を使う。1 行に枠線つきの区画が 7 つ並ぶと
  煩雑になる。
- 凡例は上に 1 行で置き、ラベルは両端と中点にだけつける。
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
    # 項目の間に 1 つ隙間を入れ、最初の項目を一番上に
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
    for i in ITEMS:   # 項目ラベルはブロックごとに 1 回、条件ラベルの左に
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
