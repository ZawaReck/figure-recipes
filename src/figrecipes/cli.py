"""figrecipes コマンド。

    figrecipes list                          # レシピの一覧
    figrecipes add 01 [05 ...] [--to figures] # レシピとサンプルデータを手元にコピー
    figrecipes init-style [--to figures]     # 色・ラベルを上書きする style/ を作る
    figrecipes suggest my.csv --y score --x condition
    figrecipes check-colors "#E69F00,#56B4E9"

suggest と check-colors の引数は、それぞれ `figrecipes suggest -h` などで確認できる。
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from . import __version__

R_ONLY = {"17": "17_small_multiples"}


def _assets(kind: str) -> Path:
    # style を import すると matplotlib を読み込むので、場所の解決だけをここで行う
    pkg = Path(__file__).resolve().parent
    p = pkg / "_assets" / kind
    if p.is_dir():
        return p
    return pkg.parents[1] / {"style": "style", "data": "data", "recipes": "recipes/python",
                             "templates": "templates"}[kind]


def _recipes() -> list[Path]:
    return sorted(p for p in _assets("recipes").glob("[0-9][0-9]_*.py"))


def _find(name: str) -> Path | None:
    for p in _recipes():
        if p.stem == name or p.stem.split("_")[0] == name or p.stem.startswith(name):
            return p
    return None


def _data_files(recipe: Path) -> list[str]:
    return sorted(set(re.findall(r'fs\.read_data\("([^"]+\.csv)"\)', recipe.read_text(encoding="utf-8"))))


def _title(num: str, lang: str) -> str:
    from .suggest import RECIPES
    r = RECIPES.get(num)
    return "" if r is None else (r[2] if lang == "ja" else r[1])


# ------------------------------------------------------------------ サブコマンド
def cmd_list(a) -> int:
    ja = a.lang == "ja"
    for p in _recipes():
        num = p.stem.split("_")[0]
        print(f"{num}  {p.stem:<24} {_title(num, a.lang)}")
    for num, stem in R_ONLY.items():
        print(f"{num}  {stem:<24} {_title(num, a.lang)}  " + ("（R のみ）" if ja else "(R only)"))
    print()
    print("コピー: figrecipes add <番号>" if ja else "Copy one: figrecipes add <number>")
    return 0


def cmd_add(a) -> int:
    ja = a.lang == "ja"
    dest = Path(a.to)
    dest.mkdir(parents=True, exist_ok=True)
    copied, status = [], 0
    for name in a.recipes:
        if name in R_ONLY or name in R_ONLY.values():
            print((f"{name} は R のみ: R で figrecipes::fr_add_recipe(\"{name}\")" if ja
                   else f"{name} is R only: in R, figrecipes::fr_add_recipe(\"{name}\")"))
            status = 1
            continue
        src = _find(name)
        if src is None:
            print((f"レシピ {name} が見つからない（figrecipes list で一覧）" if ja
                   else f"no recipe {name} (see figrecipes list)"), file=sys.stderr)
            status = 1
            continue
        target = dest / src.name
        if target.exists() and not a.force:
            print((f"スキップ: {target} がすでにある（上書きは --force）" if ja
                   else f"skip: {target} exists (use --force)"))
        else:
            shutil.copy2(src, target)
            copied.append(target)
            print(("コピー: " if ja else "copied: ") + str(target))
        if not a.no_data:
            for csv in _data_files(src):
                dd = dest / "data" / csv
                if dd.exists():
                    continue
                dd.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(_assets("data") / csv, dd)
                print(("サンプルデータ: " if ja else "sample data: ") + str(dd))
    if copied and not a.no_claude:
        _copy_claude_md(dest, ja)
    if copied:
        first = copied[0]
        print()
        if ja:
            print("次に:")
            print(f"  python {first} --lang ja                  # サンプルデータで描く → {dest}/out/ja/")
            print(f"  python {first} --lang ja --data my.csv    # 自分のデータで描く")
            print("  列名・ORDER・ラベルのキーを自分のデータに合わせて書き換える。")
            print("  色やラベルを変えるなら: figrecipes init-style --to " + str(dest))
        else:
            print("Next:")
            print(f"  python {first} --lang en                  # draw with the sample data -> {dest}/out/en/")
            print(f"  python {first} --lang en --data my.csv    # draw your own data")
            print("  Edit the column names, ORDER and label keys to match your data.")
            print("  To change colours or labels: figrecipes init-style --to " + str(dest))
    return status


def _copy_claude_md(dest: Path, ja: bool) -> None:
    # Claude Code は figures/ の下のファイルを扱うときにこれを読む。利用者が書き換えるので上書きしない
    target = dest / "CLAUDE.md"
    if target.exists():
        return
    shutil.copy2(_assets("templates") / "CLAUDE.md", target)
    print(("作図ルール（Claude Code 用）: " if ja else "figure rules (for Claude Code): ") + str(target))


def cmd_init_style(a) -> int:
    ja = a.lang == "ja"
    d = Path(a.to) / "style"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("palettes.csv", "labels.csv"):
        target = d / f
        if target.exists() and not a.force:
            print((f"スキップ: {target} がすでにある" if ja else f"skip: {target} exists"))
            continue
        shutil.copy2(_assets("style") / f, target)
        print(("作成: " if ja else "created: ") + str(target))
    print()
    print("ここに書いたパレット名・ラベルのキーだけが同梱の定義を上書きする。不要な行は消してよい。\n"
          "色を変えたら: figrecipes check-colors <パレット名>" if ja else
          "Palettes and label keys listed here override the bundled ones; delete rows you do not need.\n"
          "After changing colours: figrecipes check-colors <palette>")
    return 0


# ------------------------------------------------------------------ 入口
def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # suggest と check-colors は、それぞれのモジュールの引数解析にそのまま渡す
    if argv and argv[0] == "suggest":
        from .suggest import main as m
        return m(argv[1:])
    if argv and argv[0] == "check-colors":
        from .colorcheck import main as m
        return m(argv[1:])

    ap = argparse.ArgumentParser(prog="figrecipes", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"figrecipes {__version__}")
    sub = ap.add_subparsers(dest="cmd", metavar="{list,add,init-style,suggest,check-colors}")

    def common(p):
        p.add_argument("--lang", default="ja", choices=["ja", "en"], help="表示の言語（既定 ja）")

    p = sub.add_parser("list", help="レシピの一覧")
    common(p)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("add", help="レシピとサンプルデータを手元にコピーする")
    p.add_argument("recipes", nargs="+", help="番号（01）または名前（01_box_within）")
    p.add_argument("--to", default="figures", help="コピー先（既定 figures/）")
    p.add_argument("--no-data", action="store_true", help="サンプルデータをコピーしない")
    p.add_argument("--no-claude", action="store_true",
                   help="作図ルール（<コピー先>/CLAUDE.md）をコピーしない")
    p.add_argument("--force", action="store_true", help="同名のファイルを上書きする")
    common(p)
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("init-style", help="色・ラベルを上書きする style/ を作る")
    p.add_argument("--to", default="figures", help="レシピを置いたディレクトリ（既定 figures/）")
    p.add_argument("--force", action="store_true", help="既存のファイルを上書きする")
    common(p)
    p.set_defaults(func=cmd_init_style)

    sub.add_parser("suggest", help="CSV の形から図を推薦する（-h で詳細）")
    sub.add_parser("check-colors", help="パレットの色覚多様性チェック（-h で詳細）")

    a = ap.parse_args(argv)
    if not getattr(a, "func", None):
        ap.print_help()
        return 0
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
