"""帯つきの折れ線: 時間に沿った信号を条件ごとに平均する。

データ: data/timeseries.csv  (participant, condition, time_s, value)。サンプルの
時刻は不規則。

- まず各参加者を 1 つの共通グリッドに補間し（np.interp。その参加者自身の範囲外は
  NaN）、それから平均する。生のサンプルを平均すると、サンプル数の多い参加者ほど
  重みが大きくなってしまう。
- データを持つ参加者が 30% 未満のグリッド点は捨てる。両端が 1〜2 人だけに
  頼らないようにするため。
- 帯 = 参加者間の平均の 95% CI。ばらつきそのものに関心があるときは、
  10〜90 パーセンタイルの帯を代わりに使う（BAND を変える）。
- 淡い帯だけでは CVD チェックに通らない（淡くすると色の差が縮む）ので、
  線種も変える。
"""
import warnings

import numpy as np
import pandas as pd

import figstyle as fs

ORDER = ["A", "B"]
STYLES = ["-", (0, (4, 1.5))]
BAND = "ci"          # "ci" または "pct"
MIN_SHARE = 0.3


def grid_values(d, grid):
    out = []
    for _, p in d.groupby("participant"):
        p = p.sort_values("time_s")
        v = np.interp(grid, p.time_s, p.value, left=np.nan, right=np.nan)
        out.append(v)
    return np.array(out)


def draw(lang):
    fs.setup(lang)
    df = pd.read_csv(fs.DATA / "timeseries.csv")
    grid = np.linspace(0, 10, 201)
    pal = fs.palette("contrast2")
    fig, ax = fs.plt.subplots(figsize=(fs.COL_W, 1.9))
    fs.grid_y(ax)
    for c, col, ls in zip(ORDER, pal, STYLES):
        v = grid_values(df[df.condition == c], grid)
        warnings.filterwarnings("ignore", category=RuntimeWarning)   # 両端の全 NaN / n=1 の列
        n = np.sum(~np.isnan(v), axis=0)
        ok = n >= MIN_SHARE * v.shape[0]
        m = np.where(ok, np.nanmean(np.where(ok, v, 0), axis=0), np.nan)
        if BAND == "ci":
            sd = np.nanstd(v, axis=0, ddof=1)
            half = np.array([fs.t_crit(k) if k > 1 else np.nan for k in n]) * sd / np.sqrt(n)
            lo, hi = m - half, m + half
        else:
            lo, hi = np.nanpercentile(v, 10, axis=0), np.nanpercentile(v, 90, axis=0)
        lo[~ok] = hi[~ok] = np.nan
        ax.fill_between(grid, lo, hi, color=fs.opaque_over_white(col, 0.3), lw=0)
        ax.plot(grid, m, color=col, lw=1.3, ls=ls, label=fs.t(c, lang))
    ax.set_xlim(0, 10)
    ax.set_xlabel(fs.t("time_s", lang))
    ax.set_ylabel(fs.t("value", lang))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, handlelength=1.5)
    fig.tight_layout()
    fs.save(fig, "08_profile_band", lang)


if __name__ == "__main__":
    for lang in fs.langs(fs.cli(__doc__).lang):
        draw(lang)
