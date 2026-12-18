"""Box plot for a within-participant factor, with each participant's points and lines.

Data: data/within_subject.csv  (participant, condition, score) - long format,
every participant measured in every condition.

What the figure does
- Box = median and IQR, whiskers = 1.5 IQR. Outliers are not drawn by the box
  (showfliers=False) because every point is drawn anyway.
- Thin grey lines join one participant's values, so the reader sees the
  within-participant change that the boxes hide.
- White diamond = mean.
- Points are jittered horizontally only, with a fixed seed, so the figure is
  reproducible and values are not moved vertically.
- The significance bars are an example of the drawing helper: the pairs come
  from your statistics output, not from this script.
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["A", "B", "C", "D"]          # category order lives in one constant


def draw(lang: str) -> None:
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "within_subject.csv")
    pal = fs.palette("cat4")              # points
    fill = fs.palette("cat4_light")       # boxes: a separately checked light set
    x_of = {c: i for i, c in enumerate(ORDER)}
    rng = np.random.default_rng(1)
    df["x"] = df["condition"].map(x_of) + rng.uniform(-0.07, 0.07, len(df))

    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 2.1))
    fs.grid_y(ax)

    # 1) lines first, so boxes and points sit on top of them
    for _, d in df.sort_values("condition").groupby("participant"):
        ax.plot(d["x"], d["score"], color="#ADB4BC", lw=0.4, alpha=0.6, zorder=1)

    # 2) boxes. Not the point colours blended with white: lightening shrinks the
    #    colour differences, and the blended set failed the CVD check.
    data = [df.loc[df.condition == c, "score"] for c in ORDER]
    bp = ax.boxplot(data, positions=range(len(ORDER)), widths=0.5, showfliers=False,
                    patch_artist=True, medianprops=dict(color="black", lw=1.0),
                    whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6), boxprops=dict(lw=0.6),
                    zorder=2)
    for patch, col in zip(bp["boxes"], fill):
        patch.set_facecolor(col)
        patch.set_edgecolor("black")

    # 3) points and means
    for c, col in zip(ORDER, pal):
        d = df[df.condition == c]
        ax.scatter(d["x"], d["score"], s=7, color=col, edgecolor="black", linewidth=0.3, zorder=3)
        ax.scatter(x_of[c], d["score"].mean(), marker="D", s=14, color="white",
                   edgecolor="black", linewidth=0.6, zorder=4)

    ax.set_xticks(range(len(ORDER)), [fs.t(c, lang) for c in ORDER])
    ax.set_ylabel(fs.t("score", lang))
    ax.set_xlim(-0.6, len(ORDER) - 0.4)

    # example significance bars (x positions of the compared conditions)
    fs.sig_bars(ax, [(0, 2), (0, 1), (2, 3)])
    fig.tight_layout()
    fs.save(fig, "01_box_within", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
