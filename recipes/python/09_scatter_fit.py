"""Scatter plot of two continuous measures, with a fitted line and its CI per group.

Data: data/scatter.csv  (participant, group, x, y).

- Different markers as well as colours, so groups survive greyscale and CVD.
- The fit is drawn only over the range of the data (no extrapolation).
- r and n go in the legend label, not as free text on the plot.
"""
import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["G1", "G2"]
MARKERS = ["o", "^"]


def fit_ci(x, y, xs):
    X = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = resid @ resid / (len(x) - 2)
    XtXi = np.linalg.inv(X.T @ X)
    Xs = np.column_stack([np.ones_like(xs), xs])
    se = np.sqrt(np.einsum("ij,jk,ik->i", Xs, XtXi, Xs) * s2)
    yhat = Xs @ beta
    tc = fs.t_crit(len(x) - 1)
    return yhat, yhat - tc * se, yhat + tc * se


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "scatter.csv")
    pal = fs.palette("contrast2")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W * 0.7, 2.3))
    fs.grid_y(ax)
    for g, col, mk in zip(ORDER, pal, MARKERS):
        d = df[df.group == g]
        xs = np.linspace(d.x.min(), d.x.max(), 50)
        yh, lo, hi = fit_ci(d.x.values, d.y.values, xs)
        r = np.corrcoef(d.x, d.y)[0, 1]
        ax.fill_between(xs, lo, hi, color=fs.opaque_over_white(col, 0.2), lw=0)
        ax.plot(xs, yh, color=col, lw=1.0)
        ax.scatter(d.x, d.y, s=9, marker=mk, color=col, edgecolor="black", linewidth=0.3,
                   label=f"{fs.t(g, lang)} ($r$ = {r:.2f}, $n$ = {len(d)})", zorder=3)
    ax.set_xlabel(fs.t("x", lang))
    ax.set_ylabel(fs.t("y", lang))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), handletextpad=0.2, ncol=1)
    fig.tight_layout()
    fs.save(fig, "09_scatter_fit", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
