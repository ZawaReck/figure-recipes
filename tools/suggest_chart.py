#!/usr/bin/env python3
"""Suggest a recipe from the shape of a CSV file.

Looks at the columns you name (or guesses them), classifies the measure and
the design, and prints the recommended recipe, alternatives and the reasons.
The rules are the ones written out in docs/<lang>/choosing-a-chart.md; this
script is a first guess, not a decision - read the reasons.

    python tools/suggest_chart.py data/within_subject.csv --y score --x condition
    python tools/suggest_chart.py my.csv --y rt --x cond --id subj --lang ja
    python tools/suggest_chart.py data/multi_measure.csv          # no --y: wide table
    python tools/suggest_chart.py data/events.csv --start start_s --end end_s
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field

import pandas as pd

ID_GUESSES = ["participant", "participant_id", "subject", "subj", "id", "pid", "user", "user_id"]

RECIPES = {
    "01": ("01_box_within", "Box + points + lines, within-participant", "箱ひげ図＋個人の点と線（参加者内）"),
    "02": ("02_violin_between", "Violin + box + points, independent groups", "バイオリン＋箱ひげ＋点（参加者間）"),
    "03": ("03_bar_ci_two_factor", "Grouped bars + within-participant CI", "グループ化した棒＋参加者内 CI"),
    "04": ("04_interaction", "Interaction plot (means + CI lines)", "交互作用プロット（平均と CI の折れ線）"),
    "05": ("05_likert", "Likert stacked / diverging bars", "リッカートの帯グラフ（積み上げ・中央揃え）"),
    "06": ("06_proportion_bar", "Proportion bars + SD, value in bar", "割合の棒＋SD（棒の中に値）"),
    "07": ("07_slopegraph", "Slopegraph (two time points)", "スロープグラフ（2 時点）"),
    "08": ("08_profile_band", "Line + band over time / position", "時間・位置に沿った折れ線＋帯"),
    "09": ("09_scatter_fit", "Scatter + fitted line", "散布図＋回帰直線"),
    "10": ("10_ranking", "Rank distribution, stacked bars", "順位の分布（積み上げ横棒）"),
    "11": ("11_timeline", "Timeline of intervals", "区間のタイムライン"),
    "12": ("12_signed_dot", "Signed change: point + SD around 0", "符号つきの変化：0 を基準に点＋SD"),
    "13": ("13_heatmap_corr", "Correlation heat map", "相関のヒートマップ"),
    "14": ("14_count_dots", "Dot strips for small counts", "小さな整数（回数）のドット図"),
    "15": ("15_histogram", "Step histograms", "ヒストグラム（線）"),
    "16": ("16_composition", "100% stacked bars (composition)", "100% 積み上げ棒（構成比）"),
    "17": ("17_small_multiples", "Small multiples per participant (R)", "参加者ごとの小さな多数パネル（R）"),
}

MSG = {
    "binary": ("values are only 0/1: aggregate to a proportion per participant first",
               "値が 0/1 のみ：まず参加者ごとの割合に集計する"),
    "ceiling": ("mean proportion is near 100 %: CI would be invisible, draw SD",
                "平均が 100% 近く：CI は線より細くなるので SD を描く"),
    "likert": ("integers on a short bounded scale ({lo}-{hi}): treat as ordinal",
               "短い有界尺度（{lo}〜{hi}）の整数：順序尺度として扱う"),
    "rank": ("each participant's values are a permutation of 1..{k}: ranking data",
             "参加者ごとの値が 1〜{k} の並べ替え：順位データ"),
    "count": ("non-negative integers with few distinct values: counts, ties are common",
              "少数の値しかとらない 0 以上の整数：回数データで同値が多い"),
    "skew": ("positive and right-skewed (skewness {s:.1f}): use a log axis",
             "正の値で右に歪んでいる（歪度 {s:.1f}）：対数軸にする"),
    "signed": ("values on both sides of 0 and centred near it: a signed difference",
               "0 の両側に値があり 0 付近が中心：符号つきの差"),
    "continuous": ("continuous measure", "連続量"),
    "categorical": ("the measure is categorical: show composition",
                    "測定値がカテゴリ：構成比を示す"),
    "within": ("'{id}' appears in several levels of '{x}': within-participant",
               "'{id}' が '{x}' の複数の水準に現れる：参加者内"),
    "between": ("each '{id}' appears in one level only: independent groups",
                "各 '{id}' は 1 水準のみ：独立した群（参加者間）"),
    "two_levels": ("two levels within participants: the change per person is the point",
                   "参加者内の 2 水準：一人ひとりの変化が主眼"),
    "two_factors": ("two categorical factors", "カテゴリの要因が 2 つ"),
    "numeric_x_rep": ("numeric x with many values and repeated rows per participant: a profile",
                      "多数の値をとる数値の x で、参加者ごとに多数の行：プロファイル"),
    "numeric_x": ("numeric x, one row per participant: relation between two measures",
                  "数値の x で参加者あたり 1 行：2 つの指標の関係"),
    "no_x": ("no grouping column: show the distribution", "群分けの列がない：分布を示す"),
    "interval": ("start and end columns: intervals on a time line", "開始と終了の列：時間軸上の区間"),
    "wide": ("several numeric columns, no measure named: relations among measures",
             "数値の列が複数で測定値の指定がない：指標どうしの関係"),
    "few_people": ("few participants ({n}): consider one panel per person",
                   "参加者が少ない（{n} 人）：1 人 1 パネルも検討"),
    "zero_ok": ("zero is a meaningful lower bound: bars are acceptable",
                "0 が意味のある下限：棒でもよい"),
}


@dataclass
class Suggestion:
    best: str
    alternatives: list[str] = field(default_factory=list)
    reasons: list[tuple[str, dict]] = field(default_factory=list)


def msg(key: str, lang: str, **kw) -> str:
    en, ja = MSG[key]
    return (ja if lang == "ja" else en).format(**kw)


def guess_id(df: pd.DataFrame) -> str | None:
    for c in df.columns:
        if c.lower() in ID_GUESSES:
            return c
    return None


def classify_measure(s: pd.Series, df: pd.DataFrame, id_col: str | None, x_cols: list[str]):
    s = s.dropna()
    if not pd.api.types.is_numeric_dtype(s):
        return "categorical", {}
    vals = set(s.unique())
    if vals <= {0, 1}:
        return "binary", {}
    is_int = bool((s == s.round()).all())
    if is_int and s.min() >= 1 and s.max() <= 11 and s.nunique() <= 11:
        k = int(s.max())
        if id_col and set(s.unique()) == set(range(1, k + 1)):
            # a ranking: within each participant the values are exactly 1..k
            by = df.groupby(id_col)[s.name].apply(lambda v: sorted(v) == list(range(1, k + 1)))
            if by.all():
                return "rank", {"k": k}
        return "likert", {"lo": int(s.min()), "hi": int(s.max())}
    if is_int and s.min() >= 0 and s.nunique() <= 25:
        return "count", {}
    if s.min() < 0 < s.max() and abs(s.mean()) < s.std():
        return "signed", {}
    # 0.7 rather than 1: a log-normal with a typical spread for durations already
    # looks clearly skewed on a linear axis at skewness ~0.8.
    if s.min() > 0 and s.skew() > 0.7:
        return "skew", {"s": float(s.skew())}
    return "continuous", {}


def suggest(df: pd.DataFrame, y: str | None, xs: list[str], id_col: str | None,
            start: str | None, end: str | None) -> Suggestion:
    if start and end:
        return Suggestion("11", [], [("interval", {})])

    if y is None:
        num = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c != id_col]
        if len(num) >= 3 and not xs:
            return Suggestion("13", ["09"], [("wide", {})])
        raise SystemExit("name the measure with --y (or give start/end columns)")

    kind, kw = classify_measure(df[y], df, id_col, xs)
    reasons = [(kind, kw)]
    cat_x = [x for x in xs if not pd.api.types.is_numeric_dtype(df[x]) or df[x].nunique() <= 8]
    num_x = [x for x in xs if x not in cat_x]

    # measure types that decide the chart whatever the design
    if kind == "rank":
        return Suggestion("10", [], reasons)
    if kind == "likert":
        return Suggestion("05", ["14", "01"], reasons)
    if kind == "categorical":
        return Suggestion("16", [], reasons)
    if kind == "binary":
        per = df.groupby(([id_col] if id_col else []) + cat_x)[y].mean() if cat_x else df[y]
        if per.mean() > 0.85:
            reasons.append(("ceiling", {}))
        return Suggestion("06", ["01"], reasons)

    if start is None and num_x:
        x = num_x[0]
        rep = id_col and df.groupby(id_col).size().median() > 5
        if rep:
            reasons.append(("numeric_x_rep", {}))
            return Suggestion("08", ["09"], reasons)
        reasons.append(("numeric_x", {}))
        return Suggestion("09", ["13"], reasons)

    if not cat_x:
        reasons.append(("no_x", {}))
        return Suggestion("15", ["02"], reasons)

    within = False
    if id_col:
        levels_per_id = df.groupby(id_col)[cat_x[0]].nunique()
        within = bool((levels_per_id > 1).mean() > 0.5)
        reasons.append(("within" if within else "between", {"id": id_col, "x": cat_x[0]}))

    if kind == "signed":
        return Suggestion("12", ["01"], reasons)
    if kind == "count":
        return Suggestion("14", ["01" if within else "02"], reasons)

    if len(cat_x) >= 2:
        reasons.append(("two_factors", {}))
        alts = ["03", "01"]
        if df[y].min() >= 0:
            reasons.append(("zero_ok", {}))
        return Suggestion("04", alts, reasons)

    if within:
        n_levels = df[cat_x[0]].nunique()
        n_people = df[id_col].nunique()
        alts = []
        if n_people <= 12:
            reasons.append(("few_people", {"n": n_people}))
            alts.append("17")
        if n_levels == 2:
            reasons.append(("two_levels", {}))
            return Suggestion("07", ["01"] + alts, reasons)
        return Suggestion("01", alts + ["04"], reasons)

    return Suggestion("02", ["15"], reasons)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--y", help="the measure (one column)")
    ap.add_argument("--x", nargs="*", default=[], help="grouping / predictor columns")
    ap.add_argument("--id", help="participant id column (guessed if omitted)")
    ap.add_argument("--start", help="interval start column (timeline)")
    ap.add_argument("--end", help="interval end column (timeline)")
    ap.add_argument("--lang", default="en", choices=["en", "ja"])
    a = ap.parse_args(argv)

    df = pd.read_csv(a.csv, keep_default_na=False, na_values=[""])   # "None" stays a string
    id_col = a.id or guess_id(df)
    s = suggest(df, a.y, a.x, id_col, a.start, a.end)

    j = a.lang == "ja"
    name = lambda k: f"{RECIPES[k][0]}  -  {RECIPES[k][2] if j else RECIPES[k][1]}"
    print(("推奨: " if j else "Recommended: ") + name(s.best))
    for k in s.alternatives:
        print(("  代案: " if j else "  Alternative: ") + name(k))
    print("理由:" if j else "Why:")
    for key, kw in s.reasons:
        print("  - " + msg(key, a.lang, **kw))
    if id_col is None:
        print("  - " + ("参加者 ID の列が見つからない：参加者内か参加者間かは判定していない（--id で指定）"
                        if j else "no participant id column found: within/between not checked (use --id)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
