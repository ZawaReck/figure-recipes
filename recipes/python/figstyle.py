"""Shared style for the matplotlib recipes.

Every recipe does

    import figstyle as fs
    fs.setup(lang)            # fonts, sizes, PDF font embedding
    ...
    fs.save(fig, "recipe_name", lang)

so that all figures share one look. Colours, labels and sizes live in
style/palettes.csv, style/labels.csv and the constants below.
"""
from __future__ import annotations

import csv
import functools
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import colors as mcolors  # noqa: E402
from matplotlib import font_manager  # noqa: E402

import logging  # noqa: E402

# Reading the macOS .ttc files makes fontTools and font_manager chatty; the
# messages are harmless (no weight "normal" in a W3 file, a padding byte).
logging.getLogger("fontTools").setLevel(logging.ERROR)
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[2]
STYLE = ROOT / "style"
DATA = ROOT / "data"
GALLERY = ROOT / "gallery"
OUT = ROOT / "out"

# ---------------------------------------------------------------- sizes
# Decide the width from the journal's column width and save at that size, so
# the figure is placed at 100 % and a 7 pt font prints as 7 pt.
MM = 1 / 25.4
COL_W = 84 * MM        # one column of a two-column layout
FULL_W = 172 * MM      # full text width
BASE_PT = 7.0          # figure text: 1-2 pt smaller than the body text

# Japanese fonts, first one found wins. Hiragino is macOS, Noto / IPAex are
# installable everywhere, BIZ UD / Yu Gothic are Windows.
JA_FONTS = ["Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans CJK JP",
            "Noto Sans JP", "IPAexGothic", "BIZ UDPGothic", "Yu Gothic", "Meiryo"]
EN_FONTS = ["Helvetica", "Arial", "Liberation Sans", "DejaVu Sans"]

# macOS ships Hiragino as .ttc files that matplotlib does not always index.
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
            except Exception:  # pragma: no cover - font file unreadable
                pass
    return {f.name for f in font_manager.fontManager.ttflist}


def pick_font(lang: str) -> list[str]:
    have = _available_families()
    wanted = JA_FONTS if lang == "ja" else EN_FONTS
    found = [f for f in wanted if f in have]
    if lang == "ja" and not found:
        raise RuntimeError(
            "No Japanese font found. Install Noto Sans CJK JP or IPAexGothic "
            "(see docs/en/fonts.md), or run with --lang en.")
    # Latin fallback after the Japanese font keeps digits readable if a glyph is missing.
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
        "axes.axisbelow": True,          # grid behind the data
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "lines.linewidth": 1.0,
        "axes.unicode_minus": False,     # Japanese fonts often lack U+2212
        "mathtext.fontset": "custom",    # math text in the same font as the labels
        "mathtext.rm": fam[0],
        "mathtext.it": "Arial:italic" if lang == "ja" else f"{fam[0]}:italic",
        "pdf.fonttype": 42,              # embed the font, not Type 3 (journals reject Type 3)
        "ps.fonttype": 42,
        "savefig.dpi": 300,
        "figure.dpi": 100,
    })


def grid_y(ax) -> None:
    """Light horizontal guides only; vertical ones add nothing to categorical x."""
    ax.yaxis.grid(True, color="0.85", linewidth=0.4)
    ax.xaxis.grid(False)


# ---------------------------------------------------------------- palette
@functools.lru_cache(maxsize=None)
def _palettes() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    with (STYLE / "palettes.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.setdefault(row["palette"], []).append(row["hex"])
    return out


def palette(name: str, n: int | None = None) -> list[str]:
    cols = _palettes()[name]
    if n is not None:
        if n > len(cols):
            raise ValueError(f"palette {name} has {len(cols)} colours, {n} requested")
        cols = cols[:n]
    return cols


def opaque_over_white(color, alpha: float) -> tuple[float, float, float]:
    """Pre-blend a colour with white instead of drawing it transparent.

    A transparent fill lets grid lines and overlapping marks show through and
    changes colour where two marks overlap; a pre-blended opaque colour does not.
    """
    r, g, b = mcolors.to_rgb(color)
    return (1 - alpha + alpha * r, 1 - alpha + alpha * g, 1 - alpha + alpha * b)


def text_color_on(fill) -> str:
    """Black or white text, whichever reads better on the given fill."""
    r, g, b = mcolors.to_rgb(fill)
    return "white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.55 else "black"


# ---------------------------------------------------------------- labels (i18n)
@functools.lru_cache(maxsize=None)
def _labels() -> dict[str, dict[str, str]]:
    with (STYLE / "labels.csv").open(encoding="utf-8") as f:
        return {row["key"]: row for row in csv.DictReader(f)}


def t(key: str, lang: str) -> str:
    """Translated label. Unknown keys are returned as they are."""
    row = _labels().get(key)
    if row is None:
        return key
    return (row.get(lang) or row["en"]).replace("\\n", "\n")


def tick_labels(keys, lang: str, wrap: bool = False) -> list[str]:
    """Translated tick labels; wrap=True breaks at the first space.

    English level names ("Condition A") are much longer than Japanese ones
    ("条件 A") and collide in narrow figures. Breaking the line is better than
    shrinking the font or rotating the labels.
    """
    out = [t(k, lang) for k in keys]
    return [s.replace(" ", "\n", 1) for s in out] if (wrap and lang == "en") else out


# ---------------------------------------------------------------- statistics helpers
def t_crit(n: int, level: float = 0.95) -> float:
    try:
        from scipy import stats
        return float(stats.t.ppf(0.5 + level / 2, n - 1))
    except ImportError:  # normal approximation is fine for a figure
        return 1.96


def within_ci(df, id_col: str, cond_cols: list[str], y: str, level: float = 0.95):
    """Cousineau-Morey within-participant CI.

    Removes between-participant variance (subtract each participant's mean, add
    the grand mean back), then corrects for the number of cells J. Use it only
    when every participant contributes to every cell.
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


# ---------------------------------------------------------------- annotation helpers
def assign_levels(pairs: list[tuple[float, float]]) -> list[int]:
    """Stack significance bars: shortest span first, share a level when x ranges do not overlap."""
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
    """Draw bracket-less significance bars (a line with small square ends).

    Spacing is given in inches and converted to data units, so it looks the
    same in every panel whatever the y range. Returns the top y used, so the
    caller can extend ylim without adding ticks beyond the scale.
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
    """Extend ylim for annotations but keep ticks inside the scale (e.g. 1-7)."""
    ax.set_yticks([v for v in ax.get_yticks() if lo - 1e-9 <= v <= hi + 1e-9])


# ---------------------------------------------------------------- output
def save(fig, name: str, lang: str, png: bool = True) -> list[Path]:
    """Write out/<lang>/python/<name>.pdf and gallery/<lang>/python/<name>.png."""
    paths = []
    pdf = OUT / lang / "python" / f"{name}.pdf"
    pdf.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pdf, bbox_inches="tight", pad_inches=0.02)
    paths.append(pdf)
    if png:
        p = GALLERY / lang / "python" / f"{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor="white")
        paths.append(p)
    plt.close(fig)
    return paths


def langs(arg: str) -> list[str]:
    return ["en", "ja"] if arg == "both" else [arg]


def cli(desc: str):
    import argparse
    ap = argparse.ArgumentParser(description=desc)
    ap.add_argument("--lang", default="both", choices=["en", "ja", "both"])
    return ap.parse_args()
