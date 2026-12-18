"""Timeline of intervals: which state each participant was in, and when.

Data: data/events.csv  (participant, state, start_s, end_s).

- One row per participant, intervals drawn with broken_barh.
- State 1 (the most common, the "background" state) is light grey so the
  rarer states stand out; the rarer states get distinct hues *and* one of them
  a hatch, so they survive greyscale.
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
