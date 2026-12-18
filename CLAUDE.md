# CLAUDE.md

Claude Code がこのリポジトリで作業するときの手引きです。
(Guidance for Claude Code. The base language of this repository is Japanese; see "言語" below. Reply to the user in the language they write in.)

## 言語

このリポジトリの基本言語は日本語です。英語は、海外の利用者のための副の言語として保ちます。

| 対象 | 言語 |
|---|---|
| README・ドキュメント | 日本語が正本（`README.md`、`docs/ja/`）。英語版（`README.en.md`、`docs/en/`）は内容を同期して保つ |
| コードのコメント・docstring・CLI のヘルプ | 日本語 |
| 識別子（関数名・変数名・列名・ファイル名・ラベルのキー） | 英語 |
| ツールの出力 | 既定は日本語、`--lang en` で英語 |
| 図の文字 | 日英の両方を出力（`--lang both` が既定）。`style/labels.csv` の en・ja 列を必ず両方埋める |
| コミットメッセージ・Issue・PR | 日本語 |

日本語の表記は、句読点に「、」「。」、日本語の括弧書きに全角の（）を使い、和文と欧文・数字の間には半角スペースを入れます（「条件 A」「95% CI」）。「被験者」ではなく「参加者」を使います。

## このリポジトリは何か

論文用の統計グラフを matplotlib と ggplot2 で作るための、レシピとノウハウ集です。Python パッケージ（`src/figrecipes/`、コマンド `figrecipes`）と R パッケージ（`r/figrecipes/`）として配布し、利用者はレシピを自分のプロジェクトにコピーして使います。利用者がこのリポジトリを使う目的は、たいてい次のどれかです。

1. **自分のデータに合う図を作りたい** → `figrecipes suggest` で推薦を得て、`figrecipes add <番号>` でレシピを手元にコピーして改変する（`templates/CLAUDE.md` の「新しい図を作るとき」）
2. **パレットが色覚多様性に対応しているか確かめたい** → `figrecipes check-colors`（R では `fr_check_colors()`）
3. **このリポジトリにレシピやパレットを足したい** → 下の「レシピを追加するとき」

ドキュメントの正本は `docs/ja/` と `docs/en/` です（内容は同じ）。判断に迷ったら、図の種類は `choosing-a-chart.md`、色は `color.md`、フォントは `fonts.md`、大きさ・注記・チェックリストは `layout.md` を読んでください。

## コマンド

```bash
make setup                   # 初回のみ: .venv を作り、figrecipes を編集可能モード（pip install -e）で入れる

make all                     # データ生成 → R へ同期 → Python の図 → R の図 → 色のチェック → README のギャラリー更新
make python LANG_ARG=ja      # Python のレシピだけ（LANG_ARG = en | ja | both）
make r                       # R のレシピだけ（R パッケージを .rlib/ に入れてから実行）
make check-sync              # R パッケージの inst/ が正本とずれていないか。コミット前に必ず実行
make colors                  # 全パレットの色覚チェック（悪い例を含むので FAIL が出るのは正常）
make gallery                 # README.md / README.en.md のギャラリー表を gallery/ から作り直す
make build                   # wheel と sdist を dist/ に作る

.venv/bin/python recipes/python/01_box_within.py --lang ja --out out/python   # 1 本だけ
R_LIBS=.rlib Rscript recipes/r/01_box_within.R --lang=en --out=out/r          # R は --lang= の形

.venv/bin/figrecipes suggest data/likert.csv --y response --x condition item     # 英語は --lang en
.venv/bin/figrecipes check-colors "#E69F00,#56B4E9,#009E73" --preview /tmp/check.png
```

レシピは `--out` を省くとスクリプトの隣の `out/` に書きます。`make` は `out/<python|r>/<lang>/` に書き、PNG だけを `gallery/<lang>/<python|r>/` にコピーします。

R の PNG は、コードを変えていなくても、まれに別のレイアウトで描き直されることがあります（macOS の Cairo で確認。埋め込みフォントは同じ W4 で、原因は特定できていません）。`make all` のあとに、変更していないレシピの `gallery/*/r/*.png` が差分に出たら、`git checkout -- <file>` で戻し、コミットに含めないでください。

テストスイートや linter はありません。変更の確認は「レシピを実行し、出力した PNG を目で見る」ことです。図を変えたら、必ず `gallery/` の PNG を開いて**日英の両方**を確認してください。英語の水準名は長く、日本語では起きない重なりが出ます。

Python パッケージの依存は matplotlib・numpy・pandas だけです（scipy は任意）。R パッケージの依存は ggplot2・dplyr・scales・rlang だけです（colorspace は任意）。これ以外のパッケージ（patchwork、ragg、jsonlite など）に依存させないでください。R の CSV は base R の `read.csv` で読みます。

## 構成と、唯一の定義の置き場所

```
style/palettes.csv     色の唯一の定義（Python と R の両方が読む）。列: palette,kind,index,hex,note
style/labels.csv       図に出す文字の唯一の定義。列: key,en,ja
recipes/python/NN_*.py, recipes/r/NN_*.R   レシピ。番号は Python と R で共通
data/*.csv             合成データ（tools/make_dummy_data.py が生成）
src/figrecipes/style.py       Python の共通設定（フォント、大きさ、入出力、CI、有意差の線）。レシピは `from figrecipes import style as fs`
src/figrecipes/cli.py         figrecipes コマンド（list / add / init-style / suggest / check-colors）
src/figrecipes/suggest.py     図の推薦（RECIPES と判断の規則）
src/figrecipes/colorcheck.py  色覚多様性のチェック
r/figrecipes/R/style.R        R の共通設定（同上）。レシピは `library(figrecipes)`
r/figrecipes/R/recipes.R      fr_add_recipe / fr_list_recipes / fr_init_style
r/figrecipes/R/colorcheck.R   fr_check_colors（Python 版と同じ計算）
r/figrecipes/inst/            style/・data/・recipes/r/・templates/ の写し。make sync-r が作る。手で編集しない
templates/CLAUDE.md           利用者に配る作図ルール。add のとき figures/CLAUDE.md としてコピーされる
gallery/<lang>/<python|r>/*.png   プレビュー（コミットする）
```

- **正本は `style/`・`data/`・`recipes/`・`templates/` です。** Python パッケージはビルド時に取り込み（`pyproject.toml` の `force-include`）、R パッケージには `make sync-r` で写します。正本を変えたら `make sync-r` を実行し、`r/figrecipes/inst/` の変更も一緒にコミットします。
- レシピは利用者の手元にコピーされて実行されます。レシピの中でリポジトリ内のパスを前提にしないでください。データは `fs.read_data("x.csv")` / `fr_read_data("x.csv")` で読み（`--data` → スクリプトの隣の `data/` → 同梱のサンプルの順に探す）、保存は `fs.save()` / `fr_save()` を使います。
- 利用者は、スクリプトの隣の `style/palettes.csv`・`labels.csv`（または環境変数 `FIGRECIPES_STYLE`）で、パレット名・ラベルのキー単位で同梱の定義を上書きできます。
- Python の色覚チェックと R の `fr_check_colors()` は同じ計算です。片方を変えたら、もう片方も変え、同じパレットで同じ数値になることを確かめます。

## 作図のルール（利用者にも配る）

レシピの描き方・色・フォントのルールは `templates/CLAUDE.md` が正本です。このファイルは `figrecipes add` / `fr_add_recipe()` が利用者のプロジェクトの `figures/CLAUDE.md` としてコピーし、利用者の Claude Code もこのルールに従います。このリポジトリのレシピも同じルールで書きます。

@templates/CLAUDE.md

- 作図のルールを変えるときは `templates/CLAUDE.md` を直し、`make sync-r` を実行します。利用者の手元で読まれるので、このリポジトリの中のパス（`docs/` など）ではなく GitHub の URL で参照し、`make` など開発用のコマンドを書かないでください。
- 利用者がこのリポジトリの中で自分の実データを使って図を作ろうとしたら、出力やデータをコミットしないよう伝え、`figrecipes add` で自分のプロジェクトにコピーして使う方法を案内してください（`data/` と `gallery/` はコミットされます）。

## 開発で守ること

### データ

- **このリポジトリは public です。** 実在の研究・参加者・組織のデータや、それを推測させる記述を入れないでください。データは `tools/make_dummy_data.py` で合成し、変数名は `condition`、`score`、`Measure 1` のような中立なものにします。
- `make_dummy_data.py` は、ファイルごとに独立した乱数列（`SEED + k`）を使っています。生成器を足すときは `GENERATORS` の**末尾**に追加し、既存のデータが変わらないようにします。

### 色（`docs/*/color.md`）

- パレットを足したり変えたりしたら、`figrecipes check-colors <name>` を実行し、結果を `docs/en/color.md` と `docs/ja/color.md` の表に反映します。表は手で書かず、スクリプトの出力から作ります。
- `pastel4`、`fourtone_light`、`dark2_6` は**悪い例**として残しているパレットです。削除しないでください（`docs/*/color.md` の教訓の例として使っています）。淡くした `okabe_ito4`（55%）が FAIL することも同じ節に書いています。
- 色覚チェックの模擬（Machado 2009）と色差（CIEDE2000）は、R の `colorspace` と Sharma ら（2005）の検算値に一致することを確かめてあります。計算を変えたら、同じ照合をやり直してください。

### フォント（`docs/*/fonts.md`）

- matplotlib は `pdf.fonttype = 42` を保ちます（Type 3 にしない）。確認は `pdffonts out/python/ja/<name>.pdf` で行います。
- `fr_save()` は Cairo の装置（`cairo_pdf`、`png(type = "cairo")`）で書きます。既定の `pdf()` 装置はヒラギノの字幅を測れないので、変えないでください。
- 日本語フォントの候補（macOS はヒラギノ、Linux は Noto Sans CJK JP / IPAex、Windows は游ゴシック）は `style.py` と `style.R` の両方にあります。片方だけを変えないでください。

## 利用者のデータで図を作るとき

上の `templates/CLAUDE.md` の「新しい図を作るとき」に従います。作業は利用者のプロジェクトで行い、このリポジトリには利用者のデータを置きません。

## レシピを追加するとき

1. 必要なら `tools/make_dummy_data.py` に生成器を足し（`GENERATORS` の末尾に）、`data/README.md` の表に 1 行足します。
2. `recipes/python/NN_name.py`（と、あれば `recipes/r/NN_name.R`）を、既存のレシピと同じ形で書きます。
   - 冒頭の docstring / コメントに、使うデータ、データの形、描き方の判断とその理由を書きます。
   - データは `fs.read_data("x.csv")` / `fr_read_data("x.csv")` で読みます（`fr_add_recipe` と `figrecipes add` は、この呼び出しから同梱するサンプルデータを判断します）。
   - `for lang in fs.langs(fs.cli(__doc__).lang): draw(lang)` / `for (lang in fr_langs())` で日英の両方を出力します。
   - 新しく使う文字列は、`style/labels.csv` に en と ja を両方足します。
3. `src/figrecipes/suggest.py` の `RECIPES` に登録し、判断の規則に組み込みます。`docs/en/choosing-a-chart.md` と `docs/ja/choosing-a-chart.md` の表とフローチャートにも反映します。
4. `tools/update_readme_gallery.py` の `TITLES` に日英のタイトルを足し、`make all` と `make check-sync` を実行します。R だけのレシピなら `src/figrecipes/cli.py` の `R_ONLY` にも足します。
5. 生成された日英の PNG を確認してから、コミットします。

## ドキュメントを変えるとき

- 日本語版（`docs/ja/`、`README.md`）を先に書き、英語版（`docs/en/`、`README.en.md`）を同じ内容にそろえます。片方だけを変えたままにしないでください。
- README のギャラリー表は `<!-- gallery:start -->` と `<!-- gallery:end -->` の間を `make gallery` が書き換えます。手で編集しないでください。
