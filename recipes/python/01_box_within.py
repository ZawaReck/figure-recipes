"""参加者内要因の箱ひげ図。参加者ごとの点と線を重ねる。

データ: data/within_subject.csv  (participant, condition, score) - long 形式。
すべての参加者をすべての条件で測定。

この図がしていること
- 箱 = 中央値と IQR、ひげ = 1.5 IQR。どのみち全点を描くので、箱では外れ値を
  描かない（showfliers=False）。
- 細い灰色の線で 1 人の参加者の値を結び、箱では見えない参加者内の変化を
  読み手に見せる。
- 白い菱形 = 平均。
- 点は固定シードで水平方向にだけずらす（ジッター）。図が再現可能になり、値が
  縦方向に動かない。
- 有意差バーは描画ヘルパーの例。比較のペアはこのスクリプトではなく、
  自分の統計解析の出力から持ってくる。
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["A", "B", "C", "D"]          # カテゴリの順序は 1 つの定数にまとめる


def draw(lang: str) -> None:
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "within_subject.csv")
    pal = fs.palette("cat4")              # 点
    fill = fs.palette("cat4_light")       # 箱: 別途チェック済みの淡色セット
    x_of = {c: i for i, c in enumerate(ORDER)}
    rng = np.random.default_rng(1)
    df["x"] = df["condition"].map(x_of) + rng.uniform(-0.07, 0.07, len(df))

    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 2.1))
    fs.grid_y(ax)

    # 1) 線を先に描き、箱と点がその上に乗るようにする
    for _, d in df.sort_values("condition").groupby("participant"):
        ax.plot(d["x"], d["score"], color="#ADB4BC", lw=0.4, alpha=0.6, zorder=1)

    # 2) 箱。点の色を白と混ぜたものは使わない。淡くすると色の差が縮み、
    #    混ぜたセットは CVD チェックに通らなかった。
    data = [df.loc[df.condition == c, "score"] for c in ORDER]
    bp = ax.boxplot(data, positions=range(len(ORDER)), widths=0.5, showfliers=False,
                    patch_artist=True, medianprops=dict(color="black", lw=1.0),
                    whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6), boxprops=dict(lw=0.6),
                    zorder=2)
    for patch, col in zip(bp["boxes"], fill):
        patch.set_facecolor(col)
        patch.set_edgecolor("black")

    # 3) 点と平均
    for c, col in zip(ORDER, pal):
        d = df[df.condition == c]
        ax.scatter(d["x"], d["score"], s=7, color=col, edgecolor="black", linewidth=0.3, zorder=3)
        ax.scatter(x_of[c], d["score"].mean(), marker="D", s=14, color="white",
                   edgecolor="black", linewidth=0.6, zorder=4)

    ax.set_xticks(range(len(ORDER)), [fs.t(c, lang) for c in ORDER])
    ax.set_ylabel(fs.t("score", lang))
    ax.set_xlim(-0.6, len(ORDER) - 0.4)

    # 有意差バーの例（比較する条件の x 位置）
    fs.sig_bars(ax, [(0, 2), (0, 1), (2, 3)])
    fig.tight_layout()
    fs.save(fig, "01_box_within", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
