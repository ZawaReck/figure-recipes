"""スロープグラフ: 2 時点の間を参加者ごとに 1 本の線で結ぶ。

データ: data/pre_post.csv  (participant, time pre/post, value)。

- 変化が人によらず一貫しているかを示せる。これは 2 つの箱では示せない。
- 個人の線は灰色、平均の線は太く色つきにし、その横に平均の変化量を書く。
"""
import pandas as pd

import figstyle as fs


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "pre_post.csv")
    w = df.pivot(index="participant", columns="time", values="value")[["pre", "post"]]
    col = fs.palette("contrast2")[0]
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.5, 2.1))
    for _, r in w.iterrows():
        ax.plot([0, 1], r.values, color="0.6", lw=0.5, alpha=0.8, marker="o", ms=2,
                mfc="white", mec="0.45", mew=0.5)
    m = w.mean()
    ax.plot([0, 1], m.values, color=col, lw=1.8, marker="D", ms=4, mec="black", mew=0.5, zorder=3)
    d = m["post"] - m["pre"]
    ax.annotate(f"Δ = {d:+.1f}", xy=(1, m["post"]), xytext=(6, 0), textcoords="offset points",
                va="center", color=col, fontsize=fs.BASE_PT - 0.5)
    ax.set_xticks([0, 1], [fs.t("pre", lang), fs.t("post", lang)])
    ax.set_xlim(-0.25, 1.35)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel(fs.t("value", lang))
    fig.tight_layout()
    fs.save(fig, "07_slopegraph", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
