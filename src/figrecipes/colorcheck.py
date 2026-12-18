"""カテゴリ用パレットが色覚多様性（CVD）に対して安全かを検査する。

パレットごとに次を行う。

1. P 型・D 型・T 型の見え方をシミュレートする（Machado, Oliveira & Fernandes 2009、
   重症度 1.0、線形 RGB で適用）。
2. すべての色の組について、通常の見え方と各シミュレーションのそれぞれで
   CIEDE2000 色差を計算する。
3. 明度の散らばりを検査する（グレースケールで印刷した図や、全色盲の人が見る図では
   L* しか残らない）。
4. 各色と背景のコントラストを検査する（WCAG 2.x 1.4.11 はグラフィック要素に
   3:1 を求める）。

表を表示し、不合格の組が 1 つでもあれば終了コード 1 を返す。プレビュー PNG も書き出せる。

しきい値は実用上の既定値であって規格ではない。Adobe Color のアクセシビリティツール
（https://color.adobe.com/create/color-accessibility）は独自の非公開の基準を使うので、
そちらでも照合すること。docs/*/color.md を参照。

使い方:
    figrecipes check-colors                         # 全パレット（同梱＋自分の style/palettes.csv）
    figrecipes check-colors okabe_ito               # 名前で 1 つのパレットを指定
    figrecipes check-colors "#E69F00,#56B4E9"       # その場で指定する hex のリスト
    figrecipes check-colors okabe_ito --preview out.png
    figrecipes check-colors okabe_ito --lang en     # 英語で表示
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np


# Machado et al. (2009)、重症度 1.0。線形 RGB をシミュレート後の線形 RGB に写す行列。
CVD_MATRICES = {
    "protan": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998],
    ]),
    "deutan": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881],
    ]),
    "tritan": np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809, 0.147602],
        [0.004733, 0.691367, 0.303900],
    ]),
}

# 既定のしきい値（CIEDE2000）。FAIL 未満では 2 色を取り違えやすい。
# FAIL 以上 WARN 未満では、並べれば区別できるが、小さい・細い・離れている場合
# （点、線、凡例のキー）には区別できない。
DE_FAIL = 6.0
DE_WARN = 12.0
L_SPREAD_WARN = 8.0       # グレースケールで読むための、隣り合う色の L* の最小差
CONTRAST_MIN = 3.0        # WCAG 1.4.11 の非テキストのコントラスト


# --------------------------------------------------------------------- 色の計算
def hex_to_rgb(h: str) -> np.ndarray:
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"not a 6-digit hex colour: #{h}")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def rgb_to_hex(rgb: np.ndarray) -> str:
    v = np.clip(np.round(np.asarray(rgb) * 255), 0, 255).astype(int)
    return "#{:02X}{:02X}{:02X}".format(*v)


def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb: np.ndarray, kind: str) -> np.ndarray:
    if kind == "normal":
        return rgb
    lin = srgb_to_linear(rgb)
    return linear_to_srgb(lin @ CVD_MATRICES[kind].T)


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    lin = srgb_to_linear(rgb)
    m = np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])  # D65 の白色点
    eps, k = 216 / 24389, 24389 / 27
    f = np.where(xyz > eps, np.cbrt(xyz), (k * xyz + 16) / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def ciede2000(lab1: np.ndarray, lab2: np.ndarray) -> float:
    """CIEDE2000 (Sharma, Wu & Dalal 2005), kL = kC = kH = 1."""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dhp / 2))
    Lbp = (L1 + L2) / 2
    Cbp = (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbp = (h1p + h2p + 360) / 2
    else:
        hbp = (h1p + h2p - 360) / 2
    T = (1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp))
         + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63)))
    dtheta = 30 * np.exp(-(((hbp - 275) / 25) ** 2))
    Rc = 2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2)
    Sc = 1 + 0.045 * Cbp
    Sh = 1 + 0.015 * Cbp * T
    Rt = -np.sin(np.radians(2 * dtheta)) * Rc
    return float(np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2
                         + Rt * (dCp / Sc) * (dHp / Sh)))


def relative_luminance(rgb: np.ndarray) -> float:
    lin = srgb_to_linear(rgb)
    return float(0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])


def contrast_ratio(rgb1: np.ndarray, rgb2: np.ndarray) -> float:
    l1, l2 = sorted([relative_luminance(rgb1), relative_luminance(rgb2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


# --------------------------------------------------------------------- パレット
def load_palettes() -> tuple[dict[str, list[str]], dict[str, str]]:
    """同梱のパレットと、利用者の style/palettes.csv（あれば）を重ねたもの。"""
    from .style import palettes_with_kinds
    cols, kinds = palettes_with_kinds()
    return {k: list(v) for k, v in cols.items()}, dict(kinds)


def resolve(spec: str, pals: dict[str, list[str]]) -> tuple[str, list[str]]:
    if spec in pals:
        return spec, pals[spec]
    cols = [c for c in spec.replace(" ", "").split(",") if c]
    for c in cols:
        hex_to_rgb(c)
    return "custom", ["#" + c.lstrip("#").upper() for c in cols]


# --------------------------------------------------------------------- レポート
def check(name: str, colours: list[str], kind: str = "qualitative", background: str = "#FFFFFF",
          de_fail: float = DE_FAIL, de_warn: float = DE_WARN) -> dict:
    rgb = [hex_to_rgb(c) for c in colours]
    bg = hex_to_rgb(background)
    out = {"name": name, "kind": kind, "colours": colours, "pairs": [], "fail": False, "warn": False,
           "contrast": [], "lightness": []}
    for kind in ("normal", "protan", "deutan", "tritan"):
        labs = [rgb_to_lab(simulate(c, kind)) for c in rgb]
        for i, j in itertools.combinations(range(len(rgb)), 2):
            de = ciede2000(labs[i], labs[j])
            status = "FAIL" if de < de_fail else ("warn" if de < de_warn else "ok")
            out["pairs"].append((kind, i, j, de, status))
            out["fail"] |= status == "FAIL"
            out["warn"] |= status == "warn"
    # 明度。連続型パレットは自身の並び順で L* が段階的に変わらないと、グレースケールで
    # 読めない。カテゴリ型と発散型のパレットは報告するだけにする（発散型は両側で同じ明度を
    # 意図的に対にしている）。これらで印刷が重要なら、マーカー・ハッチング・直接ラベルを足す。
    L = [rgb_to_lab(c)[0] for c in rgb]
    if kind == "sequential":
        for i in range(len(L) - 1):
            gap = abs(L[i + 1] - L[i])
            st = "warn" if gap < L_SPREAD_WARN else "ok"
            out["lightness"].append((i, i + 1, gap, st))
            out["warn"] |= st == "warn"
    else:
        Ls = sorted((l, i) for i, l in enumerate(L))
        for (la, ia), (lb, ib) in zip(Ls, Ls[1:]):
            gap = lb - la
            out["lightness"].append((ia, ib, gap, "info" if gap < L_SPREAD_WARN else "ok"))
    for i, c in enumerate(rgb):
        cr = contrast_ratio(c, bg)
        out["contrast"].append((i, cr, "warn" if cr < CONTRAST_MIN else "ok"))
    return out


# 表示するメッセージ（日本語・英語）。FAIL / warn / ok / info / PASS は grep で探せるよう、
# どちらの言語でもそのまま残す。
MSG = {
    "ja": {
        "pass_warn": "PASS（警告あり）",
        "header": "\n== {name}  [{kind}]  （{n} 色）  ->  {verdict}",
        "min_de": "   見え方ごとの最小 ΔE2000:",
        "below": "   しきい値を下回る組:",
        "grey_seq": "   warn グレースケール：隣り合う段の差が ΔL*={th} 未満:",
        "grey_info": "   info グレースケール：グレーで印刷すると似て見える"
                     "（重要ならマーカー・ハッチング・直接ラベルを使う）:",
        "contrast": "   背景とのコントラストが {th}:1 未満（マークに枠線をつけるか、線・点なら色を濃くする）:",
        "preview": "\nプレビューを {path} に書き出した",
        "adobe": "\nhttps://color.adobe.com/create/color-accessibility でも手作業で照合すること",
    },
    "en": {
        "pass_warn": "PASS (with warnings)",
        "header": "\n== {name}  [{kind}]  ({n} colours)  ->  {verdict}",
        "min_de": "   min ΔE2000 per vision type:",
        "below": "   pairs below threshold:",
        "grey_seq": "   warn greyscale: adjacent steps closer than ΔL*={th}:",
        "grey_info": "   info greyscale: these look alike when printed in grey"
                     " (use markers / hatching / direct labels if that matters):",
        "contrast": "   contrast vs background < {th}:1 (outline the mark, or darken it for lines/points):",
        "preview": "\npreview written to {path}",
        "adobe": "\nCross-check by hand at https://color.adobe.com/create/color-accessibility",
    },
}


def print_report(r: dict, verbose: bool = False, lang: str = "ja") -> None:
    m = MSG[lang]
    cs = r["colours"]
    verdict = "FAIL" if r["fail"] else (m["pass_warn"] if r["warn"] else "PASS")
    print(m["header"].format(name=r["name"], kind=r["kind"], n=len(cs), verdict=verdict))
    print("   " + "  ".join(f"[{i}]{c}" for i, c in enumerate(cs)))
    worst: dict[str, tuple] = {}
    for kind, i, j, de, st in r["pairs"]:
        if kind not in worst or de < worst[kind][2]:
            worst[kind] = (i, j, de, st)
    print(m["min_de"])
    for kind, (i, j, de, st) in worst.items():
        print(f"     {kind:<7} {de:6.1f}  [{i}] vs [{j}]  {st}")
    flagged = [p for p in r["pairs"] if p[4] != "ok"]
    if flagged:
        print(m["below"])
        for kind, i, j, de, st in sorted(flagged, key=lambda p: p[3]):
            print(f"     {st:<4} {kind:<7} [{i}]{cs[i]} vs [{j}]{cs[j]}  ΔE={de:.1f}")
    if verbose:
        for kind, i, j, de, st in r["pairs"]:
            print(f"     {kind:<7} [{i}] vs [{j}]  ΔE={de:6.1f}  {st}")
    low_l = [x for x in r["lightness"] if x[3] != "ok"]
    if low_l:
        if r["kind"] == "sequential":
            print(m["grey_seq"].format(th=L_SPREAD_WARN))
        else:
            print(m["grey_info"])
        for ia, ib, gap, _ in low_l:
            print(f"     [{ia}]{cs[ia]} vs [{ib}]{cs[ib]}  ΔL*={gap:.1f}")
    low_c = [x for x in r["contrast"] if x[2] != "ok"]
    if low_c:
        print(m["contrast"].format(th=CONTRAST_MIN))
        for i, cr, _ in low_c:
            print(f"     [{i}]{cs[i]}  {cr:.2f}:1")


def preview(results: list[dict], path: Path, lang: str = "ja") -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    kinds = ["normal", "protan", "deutan", "tritan", "greyscale"]
    n = len(results)
    fig, axes = plt.subplots(n, 1, figsize=(7, 0.35 + 1.05 * n), squeeze=False)
    for ax, r in zip(axes[:, 0], results):
        rgb = [hex_to_rgb(c) for c in r["colours"]]
        for row, kind in enumerate(kinds):
            for col, c in enumerate(rgb):
                if kind == "greyscale":
                    L = rgb_to_lab(c)[0] / 100
                    shown = np.array([L, L, L])
                else:
                    shown = simulate(c, kind)
                ax.add_patch(plt.Rectangle((col, -row), 0.95, 0.9, color=shown))
            ax.text(-0.15, -row + 0.45, kind, ha="right", va="center", fontsize=7)
        ax.set_xlim(-1.3, len(rgb))
        ax.set_ylim(-len(kinds) + 0.9, 1.05)
        ax.set_title(r["name"], fontsize=8, loc="left")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    print(MSG[lang]["preview"].format(path=path))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="figrecipes check-colors", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("palettes", nargs="*", help="パレット名（figrecipes check-colors で一覧）、またはカンマ区切りの hex")
    ap.add_argument("--background", default="#FFFFFF", help="背景色（既定 #FFFFFF）")
    ap.add_argument("--kind", default="qualitative", choices=["qualitative", "sequential", "diverging"],
                    help="その場で指定した hex のリストのパレット種別（グレースケールの判定規則が変わる）")
    ap.add_argument("--fail", type=float, default=DE_FAIL, help=f"ΔE2000 の FAIL のしきい値（既定 {DE_FAIL}）")
    ap.add_argument("--warn", type=float, default=DE_WARN, help=f"ΔE2000 の warn のしきい値（既定 {DE_WARN}）")
    ap.add_argument("--preview", type=Path, help="全シミュレーションの色見本 PNG を書き出す")
    ap.add_argument("-v", "--verbose", action="store_true", help="すべての組を表示する")
    ap.add_argument("--lang", default="ja", choices=["ja", "en"], help="出力の言語（既定 ja）")
    ap.add_argument("--style", type=Path,
                    help="自分の palettes.csv があるディレクトリ（既定: ./style/、なければ ./figures/style/）")
    a = ap.parse_args(argv)

    style = a.style or next((d for d in (Path("style"), Path("figures") / "style")
                             if (d / "palettes.csv").exists()), None)
    if style is not None:
        import os
        os.environ["FIGRECIPES_STYLE"] = str(style.resolve())
    pals, kinds = load_palettes()
    specs = a.palettes or list(pals)
    results = []
    for s in specs:
        name, cols = resolve(s, pals)
        r = check(name, cols, kinds.get(name, a.kind), a.background, a.fail, a.warn)
        print_report(r, a.verbose, a.lang)
        results.append(r)
    if a.preview:
        preview(results, a.preview, a.lang)
    print(MSG[a.lang]["adobe"])
    return 1 if any(r["fail"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
