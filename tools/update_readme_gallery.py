#!/usr/bin/env python3
"""Rewrite the gallery tables in README.md (Japanese) and README.en.md (English) from gallery/.

The tables sit between <!-- gallery:start --> and <!-- gallery:end -->.
Run it after adding or renaming a recipe (make gallery does).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TITLES = {
    "01_box_within": ("Within-participant box plot + lines", "参加者内の箱ひげ図＋個人の線"),
    "02_violin_between": ("Between groups, log axis", "参加者間のバイオリン（対数軸）"),
    "03_bar_ci_two_factor": ("Two factors, bars + within CI", "2 要因の棒＋参加者内 CI"),
    "04_interaction": ("Interaction plot", "交互作用プロット"),
    "05_likert_diverging": ("Likert, diverging", "リッカート（中央揃え）"),
    "05_likert_stacked": ("Likert, 100 % stacked", "リッカート（100% 積み上げ）"),
    "05_likert_counts": ("Likert, counts by item", "リッカート（項目ごとの人数）"),
    "06_proportion_bar": ("Proportion near the ceiling", "天井付近の割合"),
    "07_slopegraph": ("Slopegraph", "スロープグラフ"),
    "08_profile_band": ("Line + CI band", "折れ線＋CI の帯"),
    "09_scatter_fit": ("Scatter + fit", "散布図＋回帰直線"),
    "10_ranking": ("Rank distribution", "順位の分布"),
    "11_timeline": ("Timeline of intervals", "区間のタイムライン"),
    "12_signed_dot": ("Signed change around 0", "0 を基準にした変化"),
    "13_heatmap_corr": ("Correlation heat map", "相関ヒートマップ"),
    "14_count_dots": ("Small counts, ties spread sideways", "回数（同値は横に並べる）"),
    "15_histogram": ("Step histograms", "ヒストグラム（線）"),
    "16_composition": ("Composition, 100 % stacked", "構成比（100% 積み上げ）"),
    "17_small_multiples": ("One panel per participant", "参加者ごとのパネル"),
}


def table(lang: str) -> str:
    j = lang == "ja"
    names = sorted({p.stem for eng in ("python", "r") for p in (ROOT / "gallery" / lang / eng).glob("*.png")})
    head = "| | " + ("図" if j else "Figure") + " | Python | R |\n|---|---|---|---|\n"
    rows = []
    for n in names:
        title = TITLES.get(n, (n, n))[1 if j else 0]
        cells = []
        for eng, ext in (("python", "py"), ("r", "R")):
            has_png = (ROOT / "gallery" / lang / eng / f"{n}.png").exists()
            # a script may write several figures: 05_likert.py -> 05_likert_diverging.png
            script = next((q for q in sorted((ROOT / "recipes" / eng).glob(f"*.{ext}"))
                           if n == q.stem or n.startswith(q.stem + "_")), None)
            cells.append(f"[`{script.name}`](recipes/{eng}/{script.name})" if has_png and script else "–")
        eng = "python" if (ROOT / "gallery" / lang / "python" / f"{n}.png").exists() else "r"
        img = f'<img src="gallery/{lang}/{eng}/{n}.png" width="260">'
        rows.append(f"| {img} | **{n.split('_')[0]}** {title} | {cells[0]} | {cells[1]} |")
    return head + "\n".join(rows) + "\n"


def main() -> None:
    for readme, lang in (("README.md", "ja"), ("README.en.md", "en")):
        p = ROOT / readme
        s = p.read_text(encoding="utf-8")
        new = re.sub(r"(<!-- gallery:start -->\n).*?(<!-- gallery:end -->)",
                     lambda m: m.group(1) + table(lang) + m.group(2), s, flags=re.S)
        p.write_text(new, encoding="utf-8")
        print(f"updated {readme}")


if __name__ == "__main__":
    main()
