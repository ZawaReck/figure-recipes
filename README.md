# figure-recipes

[English](README.en.md)

**論文に載せる統計グラフ**を Python（matplotlib）と R（ggplot2）で作るための、レシピとノウハウ集です。Python と R のパッケージとしてインストールでき、レシピを手元のプロジェクトにコピーして使います。

- **レシピ**：参加者を対象にした実験でよく使う図をそろえています。参加者内の箱ひげ図、リッカートの帯グラフ、順位、交互作用プロット、帯つきのプロファイル、タイムラインなどです。
- **データから図を選ぶ**：CSV を読んで、合うレシピとその理由を示します。判断の規則は文書にもまとめています。
- **色覚多様性のチェック**：P 型・D 型・T 型の見え方を模擬し、全ての色の組の色差（CIEDE2000）を測ります。検査に通るパレットと、よく使われるのに通らないパレットの例も収めています。
- **日本語と英語**：図の文字は 1 つの表から読み、どのレシピも両方の言語で出力します。
- **ダミーデータ**：全てのレシピに合成データを付けています。乱数の seed は固定です。

このリポジトリのデータは、全て架空のものです。実在の研究のデータは含みません。

## 自分のプロジェクトで使う

### Python

```bash
pip install "figrecipes @ git+https://github.com/ZawaReck/figure-recipes"

figrecipes suggest my.csv --y score --x condition   # 1. データに合う図を調べる
figrecipes add 01                                  # 2. レシピとサンプルデータを figures/ にコピー
python figures/01_box_within.py --data my.csv       # 3. 自分のデータで描く → figures/out/ja/, en/
```

### R

```r
install.packages("remotes")   # 初回のみ
remotes::install_github("ZawaReck/figure-recipes", subdir = "r/figrecipes")

figrecipes::fr_add_recipe("01")                     # レシピとサンプルデータを figures/ にコピー
```

```bash
Rscript figures/01_box_within.R --data=my.csv       # 自分のデータで描く → figures/out/ja/, en/
```

コピーしたレシピの列名・`ORDER`（水準の並び順）・ラベルのキーを、自分のデータに合わせて書き換えます。`--data` を省くとサンプルデータで描くので、まず形を確かめられます。

レシピと一緒に `figures/CLAUDE.md` もコピーされます。作図のルール（色覚チェック、日英の確認、誤差線、フォントなど）をまとめたもので、[Claude Code](https://claude.com/claude-code) に図を作らせたり直させたりすると、これに従います。プロジェクトに合わせて書き換えてかまいません（2 回目以降の `add` では上書きしません）。不要なら `--no-claude`（R では `claude = FALSE`）を付けるか、消してください。

色や図の文字を変えたいときは、`figrecipes init-style`（R では `figrecipes::fr_init_style()`）で `figures/style/palettes.csv` と `labels.csv` を作り、変えたい行だけを残して書き換えます。同梱の定義のうち、そこに書いたパレット名・ラベルのキーだけが置き換わります。色を変えたら、色覚多様性のチェックに通してください。

| やりたいこと | Python | R |
|---|---|---|
| レシピの一覧 | `figrecipes list` | `fr_list_recipes()` |
| レシピを手元にコピー | `figrecipes add 01 05` | `fr_add_recipe(c("01", "05"))` |
| 色・ラベルを変える | `figrecipes init-style` | `fr_init_style()` |
| 図の推薦 | `figrecipes suggest my.csv --y ... --x ...` | （Python 版を使う） |
| 色覚多様性のチェック | `figrecipes check-colors cat4` | `fr_check_colors("cat4")` |
| 英語で表示 | `--lang en` | `lang = "en"` |

日本語で出力するには日本語フォントが必要です（macOS は標準で入っています）。[フォント](docs/ja/fonts.md)を参照してください。

## どの図を使うか

```bash
figrecipes suggest data/within_subject.csv --y score --x condition
# 推奨: 01_box_within  -  箱ひげ図＋個人の点と線（参加者内）
#   代案: 04_interaction  -  交互作用プロット（平均と CI の折れ線）
# 理由:
#   - 連続量
#   - 'participant' が 'condition' の複数の水準に現れる：参加者内
# 手元にコピー: figrecipes add 01    (R: figrecipes::fr_add_recipe("01"))
```

判断の規則と、推奨に従わないほうがよい場合は[図の選び方](docs/ja/choosing-a-chart.md)にまとめています。

## パレットは色覚多様性に対応しているか

```bash
figrecipes check-colors "#E69F00,#56B4E9,#009E73" --preview check.png
```

何を測っているか、しきい値、そして FAIL の組が出たときの対処は[色](docs/ja/color.md)にまとめています。[Adobe Color のアクセシビリティツール](https://color.adobe.com/create/color-accessibility)でも手で確かめてください。

## ギャラリー

<!-- gallery:start -->
| | 図 | Python | R |
|---|---|---|---|
| <img src="gallery/ja/python/01_box_within.png" width="260"> | **01** 参加者内の箱ひげ図＋個人の線 | [`01_box_within.py`](recipes/python/01_box_within.py) | [`01_box_within.R`](recipes/r/01_box_within.R) |
| <img src="gallery/ja/python/02_violin_between.png" width="260"> | **02** 参加者間のバイオリン（対数軸） | [`02_violin_between.py`](recipes/python/02_violin_between.py) | – |
| <img src="gallery/ja/python/03_bar_ci_two_factor.png" width="260"> | **03** 2 要因の棒＋参加者内 CI | [`03_bar_ci_two_factor.py`](recipes/python/03_bar_ci_two_factor.py) | [`03_bar_ci_two_factor.R`](recipes/r/03_bar_ci_two_factor.R) |
| <img src="gallery/ja/python/04_interaction.png" width="260"> | **04** 交互作用プロット | [`04_interaction.py`](recipes/python/04_interaction.py) | [`04_interaction.R`](recipes/r/04_interaction.R) |
| <img src="gallery/ja/r/05_likert_counts.png" width="260"> | **05** リッカート（項目ごとの人数） | – | [`05_likert_counts.R`](recipes/r/05_likert_counts.R) |
| <img src="gallery/ja/python/05_likert_diverging.png" width="260"> | **05** リッカート（中央揃え） | [`05_likert.py`](recipes/python/05_likert.py) | – |
| <img src="gallery/ja/python/05_likert_stacked.png" width="260"> | **05** リッカート（100% 積み上げ） | [`05_likert.py`](recipes/python/05_likert.py) | – |
| <img src="gallery/ja/python/06_proportion_bar.png" width="260"> | **06** 天井付近の割合 | [`06_proportion_bar.py`](recipes/python/06_proportion_bar.py) | – |
| <img src="gallery/ja/python/07_slopegraph.png" width="260"> | **07** スロープグラフ | [`07_slopegraph.py`](recipes/python/07_slopegraph.py) | [`07_slopegraph.R`](recipes/r/07_slopegraph.R) |
| <img src="gallery/ja/python/08_profile_band.png" width="260"> | **08** 折れ線＋CI の帯 | [`08_profile_band.py`](recipes/python/08_profile_band.py) | [`08_profile_band.R`](recipes/r/08_profile_band.R) |
| <img src="gallery/ja/python/09_scatter_fit.png" width="260"> | **09** 散布図＋回帰直線 | [`09_scatter_fit.py`](recipes/python/09_scatter_fit.py) | [`09_scatter_fit.R`](recipes/r/09_scatter_fit.R) |
| <img src="gallery/ja/python/10_ranking.png" width="260"> | **10** 順位の分布 | [`10_ranking.py`](recipes/python/10_ranking.py) | [`10_ranking.R`](recipes/r/10_ranking.R) |
| <img src="gallery/ja/python/11_timeline.png" width="260"> | **11** 区間のタイムライン | [`11_timeline.py`](recipes/python/11_timeline.py) | [`11_timeline.R`](recipes/r/11_timeline.R) |
| <img src="gallery/ja/python/12_signed_dot.png" width="260"> | **12** 0 を基準にした変化 | [`12_signed_dot.py`](recipes/python/12_signed_dot.py) | – |
| <img src="gallery/ja/python/13_heatmap_corr.png" width="260"> | **13** 相関ヒートマップ | [`13_heatmap_corr.py`](recipes/python/13_heatmap_corr.py) | [`13_heatmap_corr.R`](recipes/r/13_heatmap_corr.R) |
| <img src="gallery/ja/python/14_count_dots.png" width="260"> | **14** 回数（同値は横に並べる） | [`14_count_dots.py`](recipes/python/14_count_dots.py) | [`14_count_dots.R`](recipes/r/14_count_dots.R) |
| <img src="gallery/ja/python/15_histogram.png" width="260"> | **15** ヒストグラム（線） | [`15_histogram.py`](recipes/python/15_histogram.py) | – |
| <img src="gallery/ja/python/16_composition.png" width="260"> | **16** 構成比（100% 積み上げ） | [`16_composition.py`](recipes/python/16_composition.py) | – |
| <img src="gallery/ja/r/17_small_multiples.png" width="260"> | **17** 参加者ごとのパネル | – | [`17_small_multiples.R`](recipes/r/17_small_multiples.R) |
<!-- gallery:end -->

## ドキュメント

| | |
|---|---|
| [図の選び方](docs/ja/choosing-a-chart.md) | データの種類から図を選ぶ、誤差線の選び方 |
| [色](docs/ja/color.md) | 色覚の模擬、しきい値、パレット、教訓 |
| [フォント](docs/ja/fonts.md) | matplotlib と R での日本語フォント、PDF への埋め込み、Cairo の落とし穴 |
| [レイアウト](docs/ja/layout.md) | 大きさ、軸、ジッター、有意差の線、凡例、チェックリスト |
| [データ](data/README.md) | 合成データの一覧と列 |

## このリポジトリを開発する

```bash
git clone https://github.com/ZawaReck/figure-recipes.git
cd figure-recipes
make setup          # .venv を作り、figrecipes を編集可能モードでインストール
make all            # データ → Python の図 → R の図 → 色のチェック → ギャラリーの更新
make check-sync     # R パッケージに写したファイルが正本とずれていないか
```

```
style/             palettes.csv, labels.csv（正本。Python と R で共通）
data/              合成データの CSV（tools/make_dummy_data.py で生成）
recipes/python/    Python のレシピ（正本）
recipes/r/         R のレシピ（正本）
src/figrecipes/    Python パッケージ（style.py, cli.py, suggest.py, colorcheck.py）
r/figrecipes/      R パッケージ（inst/ は make sync-r で正本から写す）
tools/             make_dummy_data.py, update_readme_gallery.py
docs/ja, docs/en   ノウハウ
gallery/           PNG のプレビュー（リポジトリに含める）
```

Python パッケージは、ビルドのときに `style/`・`data/`・`recipes/python/` を取り込みます。R パッケージは自分のディレクトリの外を参照できないので、`make sync-r` で `r/figrecipes/inst/` に写します。

## ライセンス

MIT ライセンスです。[LICENSE](LICENSE) を参照してください。
