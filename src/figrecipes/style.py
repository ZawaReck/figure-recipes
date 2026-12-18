"""matplotlib レシピ共通のスタイル。

どのレシピも

    from figrecipes import style as fs
    args = fs.cli(__doc__)      # --lang / --data / --out
    fs.setup(lang)              # フォント、サイズ、PDF へのフォント埋め込み
    df = fs.read_data("within_subject.csv")
    ...
    fs.save(fig, "recipe_name", lang)

とすることで、すべての図の見た目をそろえる。色・ラベル・サイズは
palettes.csv、labels.csv と下記の定数にまとめてある。

自分のプロジェクトで色やラベルを変えるときは、`figrecipes init-style` で
スクリプトの隣に style/palettes.csv と style/labels.csv を作る。そこに書いた
パレット名・ラベルのキーだけが、同梱の定義を上書きする。
"""
from __future__ import annotations

import csv
import functools
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import colors as mcolors  # noqa: E402
from matplotlib import font_manager  # noqa: E402

import logging  # noqa: E402

# macOS の .ttc ファイルを読むと fontTools と font_manager が大量のメッセージを出すが、
# 害はない（W3 ファイルに weight "normal" がない、パディングバイトがある、など）。
logging.getLogger("fontTools").setLevel(logging.ERROR)
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

# ---------------------------------------------------------------- 同梱ファイルの場所
_PKG = Path(__file__).resolve().parent
_REPO = _PKG.parents[1]          # リポジトリから直接使うとき（pip install -e .）の root


def asset_dir(kind: str) -> Path:
    """同梱ファイルのディレクトリ。kind は "style" / "data" / "recipes"。

    wheel では figrecipes/_assets/<kind> に入っている。編集可能インストールでは
    そこが空なので、リポジトリの style/、data/、recipes/python/ を使う。
    """
    p = _PKG / "_assets" / kind
    if p.is_dir():
        return p
    return _REPO / {"style": "style", "data": "data", "recipes": "recipes/python"}[kind]


def script_dir() -> Path:
    """実行中のスクリプトのディレクトリ（対話環境ではカレントディレクトリ）。"""
    main = sys.argv[0] if sys.argv and sys.argv[0] not in ("", "-c") else ""
    return Path(main).resolve().parent if main and Path(main).exists() else Path.cwd()


def user_style_dir() -> Path | None:
    """上書き用の palettes.csv / labels.csv を置くディレクトリ。

    環境変数 FIGRECIPES_STYLE、なければスクリプトの隣の style/。どちらもなければ None。
    """
    env = os.environ.get("FIGRECIPES_STYLE")
    if env:
        return Path(env)
    d = script_dir() / "style"
    return d if d.is_dir() else None


# cli() が書き換える実行時の設定
_CONFIG: dict = {"data": None, "out": None}

# ---------------------------------------------------------------- サイズ
# 幅は投稿先のカラム幅から決め、そのサイズで保存する。こうすると図を 100% で
# 配置でき、7 pt のフォントが 7 pt のまま印刷される。
MM = 1 / 25.4
COL_W = 84 * MM        # 2 段組の 1 段分
FULL_W = 172 * MM      # 本文の全幅
BASE_PT = 7.0          # 図中の文字: 本文より 1〜2 pt 小さく

# 日本語フォント。最初に見つかったものを使う。Hiragino は macOS、Noto / IPAex は
# どの環境にもインストールでき、BIZ UD / Yu Gothic は Windows のもの。
JA_FONTS = ["Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans CJK JP",
            "Noto Sans JP", "IPAexGothic", "BIZ UDPGothic", "Yu Gothic", "Meiryo"]
EN_FONTS = ["Helvetica", "Arial", "Liberation Sans", "DejaVu Sans"]

# macOS の Hiragino は .ttc ファイルで、matplotlib が常に認識するとは限らない。
_MAC_FONT_FILES = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
]


@functools.lru_cache(maxsize=None)
def _available_families() -> set[str]:
    for f in _MAC_FONT_FILES:
        if Path(f).exists():
            try:
                font_manager.fontManager.addfont(f)
            except Exception:  # pragma: no cover - フォントファイルが読めない
                pass
    return {f.name for f in font_manager.fontManager.ttflist}


def pick_font(lang: str) -> list[str]:
    have = _available_families()
    wanted = JA_FONTS if lang == "ja" else EN_FONTS
    found = [f for f in wanted if f in have]
    if lang == "ja" and not found:
        raise RuntimeError(
            "No Japanese font found. Install Noto Sans CJK JP or IPAexGothic "
            "(see docs/ja/fonts.md), or run with --lang en.")
    # 日本語フォントの後ろに欧文フォントを置き、グリフが欠けても数字が読めるようにする。
    return found + [f for f in EN_FONTS if f in have]


def setup(lang: str = "en", base_pt: float = BASE_PT) -> None:
    plt.rcdefaults()
    fam = pick_font(lang)
    matplotlib.rcParams.update({
        "font.family": fam,
        "font.size": base_pt,
        "axes.titlesize": base_pt,
        "axes.labelsize": base_pt,
        "xtick.labelsize": base_pt - 0.5,
        "ytick.labelsize": base_pt - 0.5,
        "legend.fontsize": base_pt - 0.5,
        "legend.frameon": False,
        "axes.linewidth": 0.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "black",
        "axes.axisbelow": True,          # グリッドはデータの背後に
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "lines.linewidth": 1.0,
        "axes.unicode_minus": False,     # 日本語フォントには U+2212 がないことが多い
        "mathtext.fontset": "custom",    # 数式もラベルと同じフォントで
        "mathtext.rm": fam[0],
        "mathtext.it": "Arial:italic" if lang == "ja" else f"{fam[0]}:italic",
        "pdf.fonttype": 42,              # Type 3 ではなくフォントを埋め込む（Type 3 は投稿先で拒否される）
        "ps.fonttype": 42,
        "savefig.dpi": 300,
        "figure.dpi": 100,
    })


def grid_y(ax) -> None:
    """薄い水平の補助線のみ。x がカテゴリのとき、垂直の補助線は何も足さない。"""
    ax.yaxis.grid(True, color="0.85", linewidth=0.4)
    ax.xaxis.grid(False)


# ---------------------------------------------------------------- パレット
def _read_palettes(path: Path) -> tuple[dict[str, list[str]], dict[str, str]]:
    cols: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cols.setdefault(row["palette"], []).append(row["hex"])
            kinds[row["palette"]] = row.get("kind") or "qualitative"
    return cols, kinds


@functools.lru_cache(maxsize=None)
def palettes_with_kinds() -> tuple[dict[str, list[str]], dict[str, str]]:
    """同梱のパレットに、利用者の style/palettes.csv をパレット名単位で重ねたもの。"""
    cols, kinds = _read_palettes(asset_dir("style") / "palettes.csv")
    user = user_style_dir()
    if user and (user / "palettes.csv").exists():
        c2, k2 = _read_palettes(user / "palettes.csv")
        cols.update(c2)
        kinds.update(k2)
    return cols, kinds


def _palettes() -> dict[str, list[str]]:
    return palettes_with_kinds()[0]


def palette(name: str, n: int | None = None) -> list[str]:
    cols = _palettes()[name]
    if n is not None:
        if n > len(cols):
            raise ValueError(f"palette {name} has {len(cols)} colours, {n} requested")
        cols = cols[:n]
    return cols


def opaque_over_white(color, alpha: float) -> tuple[float, float, float]:
    """色を透過で描く代わりに、あらかじめ白と混ぜておく。

    透過の塗りはグリッド線や重なったマークを透かし、2 つのマークが重なる部分で色が
    変わる。あらかじめ混ぜた不透明色ではそうならない。
    """
    r, g, b = mcolors.to_rgb(color)
    return (1 - alpha + alpha * r, 1 - alpha + alpha * g, 1 - alpha + alpha * b)


def text_color_on(fill) -> str:
    """与えられた塗りの上で読みやすいほうの文字色（黒または白）。"""
    r, g, b = mcolors.to_rgb(fill)
    return "white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.55 else "black"


# ---------------------------------------------------------------- ラベル（i18n）
@functools.lru_cache(maxsize=None)
def _labels() -> dict[str, dict[str, str]]:
    """同梱のラベルに、利用者の style/labels.csv をキー単位で重ねたもの。"""
    paths = [asset_dir("style") / "labels.csv"]
    user = user_style_dir()
    if user and (user / "labels.csv").exists():
        paths.append(user / "labels.csv")
    out: dict[str, dict[str, str]] = {}
    for path in paths:
        with path.open(encoding="utf-8") as f:
            out.update({row["key"]: row for row in csv.DictReader(f)})
    return out


def t(key: str, lang: str) -> str:
    """翻訳済みのラベル。未知のキーはそのまま返す。"""
    row = _labels().get(key)
    if row is None:
        return key
    return (row.get(lang) or row["en"]).replace("\\n", "\n")


def tick_labels(keys, lang: str, wrap: bool = False) -> list[str]:
    """翻訳済みの目盛りラベル。wrap=True なら最初の空白で改行する。

    英語の水準名（"Condition A"）は日本語（"条件 A"）よりずっと長く、幅の狭い図では
    ぶつかる。フォントを小さくしたりラベルを回転したりするより、改行するほうがよい。
    """
    out = [t(k, lang) for k in keys]
    return [s.replace(" ", "\n", 1) for s in out] if (wrap and lang == "en") else out


# ---------------------------------------------------------------- 統計ヘルパー
def t_crit(n: int, level: float = 0.95) -> float:
    try:
        from scipy import stats
        return float(stats.t.ppf(0.5 + level / 2, n - 1))
    except ImportError:  # 図に使うだけなら正規近似で十分
        return 1.96


def within_ci(df, id_col: str, cond_cols: list[str], y: str, level: float = 0.95):
    """Cousineau-Morey の参加者内 CI。

    参加者間の分散を取り除き（各参加者の平均を引いて全体平均を足し戻す）、そのうえで
    セル数 J で補正する。すべての参加者がすべてのセルにデータを持つときにだけ使う。
    """
    d = df.copy()
    d["_pm"] = d.groupby(id_col)[y].transform("mean")
    d["_norm"] = d[y] - d["_pm"] + d[y].mean()
    J = d.groupby(cond_cols).ngroups
    g = d.groupby(cond_cols)
    out = g[y].agg(mean="mean", n="count").reset_index()
    sd = g["_norm"].std(ddof=1).values * np.sqrt(J / (J - 1))
    out["half"] = [t_crit(n, level) * s / np.sqrt(n) for s, n in zip(sd, out["n"])]
    out["lo"] = out["mean"] - out["half"]
    out["hi"] = out["mean"] + out["half"]
    return out


# ---------------------------------------------------------------- 注記ヘルパー
def assign_levels(pairs: list[tuple[float, float]]) -> list[int]:
    """有意差バーを積み重ねる。範囲の短いものから置き、x の範囲が重ならなければ同じ段を共有する。"""
    order = sorted(range(len(pairs)), key=lambda i: abs(pairs[i][1] - pairs[i][0]))
    levels: list[list[tuple[float, float]]] = []
    out = [0] * len(pairs)
    for i in order:
        a, b = sorted(pairs[i])
        for k, used in enumerate(levels):
            if all(b < u0 or a > u1 for u0, u1 in used):
                used.append((a, b))
                out[i] = k
                break
        else:
            levels.append([(a, b)])
            out[i] = len(levels) - 1
    return out


def sig_bars(ax, pairs, labels=None, y0=None, gap_in=0.04, step_in=0.075, lw=0.6):
    """括弧形でない有意差バー（両端に小さな四角のついた線）を描く。

    間隔はインチで指定してデータ単位に換算するので、y の範囲によらずどのパネルでも
    同じ見た目になる。使った最上端の y を返すので、呼び出し側は尺度の範囲外に
    目盛りを足さずに ylim を広げられる。
    """
    fig = ax.figure
    fig.canvas.draw()
    y_lo, y_hi = ax.get_ylim()
    h_in = ax.get_window_extent().height / fig.dpi
    per_in = (y_hi - y_lo) / h_in
    y0 = y_hi if y0 is None else y0
    levels = assign_levels(pairs)
    top = y0
    for (a, b), k, lab in zip(pairs, levels, labels or [None] * len(pairs)):
        y = y0 + (gap_in + k * step_in) * per_in
        ax.plot([a, b], [y, y], color="black", lw=lw, marker="s", markersize=1.6,
                clip_on=False, solid_capstyle="butt")
        if lab:
            ax.text((a + b) / 2, y, lab, ha="center", va="bottom", fontsize=matplotlib.rcParams["font.size"] - 0.5)
        top = max(top, y + 0.04 * per_in)
    return top


def keep_ticks_within(ax, lo, hi) -> None:
    """注記のために ylim を広げつつ、目盛りは尺度の範囲内（例: 1〜7）にとどめる。"""
    ax.set_yticks([v for v in ax.get_yticks() if lo - 1e-9 <= v <= hi + 1e-9])


# ---------------------------------------------------------------- 入出力
def data_path(name: str) -> Path:
    """レシピが読む CSV の場所。

    --data で指定されていればそれ。なければスクリプトの隣の data/<name>、
    それもなければ同梱のサンプルデータ。
    """
    if _CONFIG["data"]:
        return Path(_CONFIG["data"])
    local = script_dir() / "data" / name
    return local if local.exists() else asset_dir("data") / name


def read_data(name: str, **kw):
    """data_path(name) を pandas で読む。"None" などの文字列は欠損値にしない。"""
    import pandas as pd
    kw.setdefault("keep_default_na", False)
    kw.setdefault("na_values", [""])
    return pd.read_csv(data_path(name), **kw)


def out_dir() -> Path:
    """出力先。--out で指定されていればそれ、なければスクリプトの隣の out/。"""
    return Path(_CONFIG["out"]) if _CONFIG["out"] else script_dir() / "out"


def save(fig, name: str, lang: str, png: bool = True) -> list[Path]:
    """<out>/<lang>/<name>.pdf と、プレビュー用の <out>/<lang>/<name>.png を書き出す。"""
    d = out_dir() / lang
    d.mkdir(parents=True, exist_ok=True)
    paths = [d / f"{name}.pdf"]
    fig.savefig(paths[0], bbox_inches="tight", pad_inches=0.02)
    if png:
        paths.append(d / f"{name}.png")
        fig.savefig(paths[1], dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)
    return paths


def langs(arg: str) -> list[str]:
    return ["en", "ja"] if arg == "both" else [arg]


def cli(desc: str):
    """レシピ共通の引数: --lang（en / ja / both）、--data（CSV）、--out（出力先）。"""
    import argparse
    ap = argparse.ArgumentParser(description=desc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="both", choices=["en", "ja", "both"], help="図の言語（既定 both）")
    ap.add_argument("--data", help="読む CSV（既定: スクリプトの隣の data/、なければ同梱のサンプル）")
    ap.add_argument("--out", help="出力先（既定: スクリプトの隣の out/）")
    a = ap.parse_args()
    _CONFIG["data"], _CONFIG["out"] = a.data, a.out
    return a
