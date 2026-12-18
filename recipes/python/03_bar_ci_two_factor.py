"""2 要因計画の、参加者内 95% CI つきグループ化棒グラフ。

データ: data/two_factor_within.csv  (participant, factor_a, factor_b, value)。

- 色相で一方の要因を表し、もう一方の要因を x 軸に置く。
- エラーバーは Cousineau-Morey の参加者内 CI。参加者ごとの全体的な水準を取り除いて
  おり、これは参加者内の検定が比較しているものに当たる。どの区間を描いたか
  （CI か SD か SE か）をキャプションに書く。
- 棒はゼロから始まる。その指標でゼロに意味がなければ、棒ではなく交互作用図
  （04）を使う。
"""
import numpy as np
import pandas as pd

import figstyle as fs

A = ["low", "mid", "high"]
B = ["X", "Y"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "two_factor_within.csv")
    s = fs.within_ci(df, "participant", ["factor_a", "factor_b"], "value")
    pal = fs.palette("contrast2")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 2.0))
    fs.grid_y(ax)
    w = 0.38
    for j, (b, col) in enumerate(zip(B, pal)):
        d = s[s.factor_b == b].set_index("factor_a").loc[A]
        x = np.arange(len(A)) + (j - 0.5) * w
        ax.bar(x, d["mean"], width=w, color=fs.opaque_over_white(col, 0.85), edgecolor="black",
               lw=0.5, label=fs.t(b, lang))
        ax.errorbar(x, d["mean"], yerr=d["half"], fmt="none", ecolor="black", elinewidth=0.6,
                    capsize=1.5, capthick=0.6)
    ax.set_xticks(range(len(A)), [fs.t(a, lang) for a in A])
    ax.set_xlabel(fs.t("factor_a", lang))
    ax.set_ylabel(fs.t("value", lang))
    ax.set_ylim(0, None)
    ax.legend(title=fs.t("factor_b", lang), loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2,
              handlelength=1, columnspacing=1, title_fontsize=fs.BASE_PT - 0.5, alignment="left")
    fig.tight_layout()
    fs.save(fig, "03_bar_ci_two_factor", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
