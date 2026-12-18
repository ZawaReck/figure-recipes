"""区間のタイムライン: 各参加者がいつ、どの状態にあったか。

データ: data/events.csv  (participant, state, start_s, end_s)。

- 参加者ごとに 1 行。区間は broken_barh で描く。
- 状態 1（もっとも多い「背景」の状態）は薄い灰色にし、まれな状態を目立たせる。
  まれな状態には異なる色相を与え、*さらに*そのうち 1 つにハッチをかけて、
  グレースケールでも見分けられるようにする。
"""
import pandas as pd
from matplotlib.patches import Patch

import figstyle as fs

STATES = ["state1", "state2", "state3"]


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "events.csv")
    ok = fs.palette("okabe_ito")
    style = {"state1": dict(facecolor="0.85", hatch=None),
             "state2": dict(facecolor=ok[4], hatch=None),
             "state3": dict(facecolor=ok[0], hatch="//////")}
    people = sorted(df.participant.unique())
    fig, ax = fs.plt.subplots(figsize=(fs.FULL_W * 0.8, 1.4))
    fs.plt.rcParams["hatch.linewidth"] = 0.4
    for y, p in enumerate(people):
        d = df[df.participant == p]
        for s in STATES:
            seg = d[d.state == s]
            ax.broken_barh(list(zip(seg.start_s, seg.end_s - seg.start_s)), (y - 0.35, 0.7),
                           edgecolor="black", lw=0.3, **style[s])
    ax.set_yticks(range(len(people)), people)
    ax.invert_yaxis()
    ax.set_xlim(0, df.end_s.max())
    ax.set_xlabel(fs.t("time_s", lang))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Patch(edgecolor="black", lw=0.3, label=fs.t(s, lang), **style[s]) for s in STATES],
              ncol=3, loc="lower right", bbox_to_anchor=(1, 1.0), handlelength=1.4)
    fig.tight_layout()
    fs.save(fig, "11_timeline", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
