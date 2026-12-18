# figures/ の作図ルール（figrecipes）

このディレクトリの図は [figrecipes](https://github.com/ZawaReck/figure-recipes) のレシピから作っています。Claude Code がここで図を作ったり直したりするときは、次のルールに従ってください。
(Figure rules for this directory, copied by `figrecipes add`. Reply to the user in the language they write in.)

このファイルは `figrecipes add`（R では `fr_add_recipe()`）がコピーしたものです。プロジェクトに合わせて書き換えてかまいません。不要なら消してください。

## ここにあるもの

```
figures/NN_*.py, NN_*.R   レシピ（コピーしたもの。自由に書き換えてよい）
figures/data/             サンプルデータ（--data を省いたときに使う）
figures/style/            色とラベルの上書き（figrecipes init-style で作る。なければ同梱の定義を使う）
figures/out/<lang>/       出力した PDF と PNG
```

共通の設定（フォント、大きさ、保存、CI）は、インストールしたパッケージの中にあります。Python は `from figrecipes import style as fs`、R は `library(figrecipes)` で読みます。パッケージの中のファイルは編集しないでください。変えたいことは、レシピか `figures/style/` に書きます。

## コマンド

```bash
python figures/01_box_within.py --data my.csv            # 日英の両方を出力（--lang ja / en で片方）
Rscript figures/01_box_within.R --data=my.csv --lang=ja  # R は --name=value の形

figrecipes list                                          # レシピの一覧
figrecipes suggest my.csv --y <測定値> --x <要因...> [--id <参加者ID>]   # データに合う図を調べる
figrecipes add <番号>                                    # レシピを足す（R: fr_add_recipe("<番号>")）
figrecipes init-style                                    # figures/style/ を作る（R: fr_init_style()）
figrecipes check-colors <パレット名 | "#hex,#hex,...">   # 色覚多様性のチェック（R: fr_check_colors()）
```

## 新しい図を作るとき

1. データの形を確かめます。ロング形式（1 行 = 1 観測）で、参加者 ID・測定値・要因の列があるか。ワイド形式なら、まずロング形式に変えます（指標間の相関を見る場合を除く）。
2. `figrecipes suggest` を実行し、推薦と理由を利用者に示します。推薦は最初の見立てにすぎません。利用者の問い（例：交互作用を見たい）に合わなければ、[図の選び方](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/choosing-a-chart.md)の「選び方を変えるべき場合」に沿って別の図を提案します。
3. 一から書かず、`figrecipes add <番号>` で一番近いレシピをコピーして改変します。列名・`ORDER`・ラベルのキーを利用者のデータに合わせ、`--data` で利用者のデータを渡します。
4. 出力した PNG を、**日本語と英語の両方**開いて確かめます。英語の水準名は長く、日本語では起きない重なりが出ます。

## 守ること

### 色

- 色の hex や図に出す文字列を、レシピに直接書きません。`fs.palette()` / `fr_palette()` と `fs.t()` / `fr_t()` を通し、変えるときは `figures/style/palettes.csv` / `labels.csv` に書きます（`figrecipes init-style` で作る。書いたパレット名・キーだけが同梱の定義を上書きする）。
- 色を足したり変えたりしたら、`figrecipes check-colors` に通してから使います。FAIL の組は使いません。
- **淡くした色は別に検査します。** 濃い色で通っても、白と混ぜると FAIL することがあります。塗りには検査に通った淡い組（`cat4_light` など）を使うか、塗りを補助的な手がかりにとどめます。
- 色だけを区別の手がかりにしません。位置・直接のラベル・マーカーの形・線種・ハッチのどれかを併用します。
- 透過（alpha）ではなく、`fs.opaque_over_white()` / `fr_opaque()` で白と事前に混ぜた不透明色を使います。
- `pastel4`、`fourtone_light`、`dark2_6` は**悪い例**として同梱しているパレットです。使いません。

### 描き方

- カテゴリの並び順は、レシピ冒頭の `ORDER` で固定します。データ上のキー（`A`, `low`）と、図に出す名前（ラベル）は分けて持ちます。
- 図の幅は投稿先の段幅に合わせ、`fs.COL_W` / `fs.FULL_W`（R は `FR_COL_MM` / `FR_FULL_MM`）を基準に決めます。原寸で貼る前提で、文字は 7 pt を基準にします。
- ジッターは**横方向だけ**です。整数の尺度（リッカート、回数）は、乱数ではなく決まったパターンで横に並べます（レシピ 14）。
- R で線と点の両方をジッターさせるときは、`position_jitter(seed=)` を層ごとに使わず、ずらした x を列としてデータに持たせます。
- 箱ひげ図に点を重ねるときは、外れ値を二重に描きません（`showfliers=False` / `outlier.shape = NA`）。
- 図の中にタイトルは入れません。誤差線の種類、*n*、印の意味はキャプションに書きます。
- 誤差線は、参加者内の計画なら参加者内 CI（`fs.within_ci` / `fr_within_ci`、Cousineau–Morey）を使います。天井付近の割合では SD を使います。

### フォントと出力

- 保存は `fs.save()` / `fr_save()` を使います。PDF にフォントが埋め込まれ（Type 3 にならない）、R では Cairo で出力されます。R で `ggsave()` や `pdf()` を直接使うと、日本語の字幅が崩れます。
- 日本語フォントは環境ごとに候補を順に探します。特定の環境にしかないフォントを決め打ちしません。見つからないときは[フォント](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/fonts.md)を参照します。

### データ

- 実データや出力をコミットしてよいかは、利用者に確かめます（研究データや個人情報を含むことがあります）。必要なら `figures/out/` や `figures/data/` を `.gitignore` に足すよう提案します。

## 詳しい説明

[図の選び方](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/choosing-a-chart.md) ・ [色](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/color.md) ・ [フォント](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/fonts.md) ・ [レイアウトとチェックリスト](https://github.com/ZawaReck/figure-recipes/blob/main/docs/ja/layout.md)
