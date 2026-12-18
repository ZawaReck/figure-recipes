# figure-recipes

[English](README.en.md)

**論文に載せる統計グラフ**を Python（matplotlib）と R（ggplot2）で作るための、サンプルコードとノウハウ集です。

- **レシピ**：参加者を対象にした実験でよく使う図をそろえています。参加者内の箱ひげ図、リッカートの帯グラフ、順位、交互作用プロット、帯つきのプロファイル、タイムラインなどです。
- **データから図を選ぶ**：判断の規則を文書にまとめ、CSV を読んでレシピとその理由を示すスクリプトも用意しました。
- **色覚多様性のチェック**：P 型・D 型・T 型の見え方を模擬し、全ての色の組の色差（CIEDE2000）を測るスクリプトです。検査に通るパレットと、よく使われるのに通らないパレットの例も収めています。
- **日本語と英語**：図の文字は 1 つの表から読み、どのレシピも両方の言語で出力します。
- **ダミーデータ**：全てのレシピに合成データを付けています。乱数の seed は固定です。

このリポジトリのデータは、全て架空のものです。実在の研究のデータは含みません。

## はじめ方

```bash
git clone https://github.com/ZawaReck/figure-recipes.git
cd figure-recipes
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make all            # データ → Python の図 → R の図 → 色のチェック
```

レシピを 1 つずつ実行することもできます。

```bash
cd recipes/python && ../../.venv/bin/python 01_box_within.py --lang ja
cd recipes/r && Rscript 01_box_within.R --lang=en
```

PDF は `out/<言語>/<python|r>/` に、PNG のプレビューは `gallery/<言語>/<python|r>/` に出力されます。

R では `ggplot2`、`dplyr`、`tidyr`、`scales` を使います（`colorspace` は任意で、色の模擬を照合するときに使います）。日本語で出力するには日本語フォントが必要です。[フォント](docs/ja/fonts.md)を参照してください。

## どの図を使うか

```bash
python tools/suggest_chart.py data/within_subject.csv --y score --x condition --lang ja
# 推奨: 01_box_within  -  箱ひげ図＋個人の点と線（参加者内）
#   代案: 04_interaction  -  交互作用プロット（平均と CI の折れ線）
# 理由:
#   - 連続量
#   - 'participant' が 'condition' の複数の水準に現れる：参加者内
```

判断の規則と、推奨に従わないほうがよい場合は[図の選び方](docs/ja/choosing-a-chart.md)にまとめています。

## パレットは色覚多様性に対応しているか

```bash
python tools/colorcheck.py "#E69F00,#56B4E9,#009E73" --preview check.png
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

## 自分のプロジェクトで使う

`style/` と、`recipes/python/figstyle.py` または `recipes/r/theme.R` をコピーし、手元のデータに一番近いレシピから始めてください。色とラベルは、スクリプトではなく CSV で変えます。

- `style/palettes.csv`：列は `palette,kind,index,hex,note`
- `style/labels.csv`：列は `key,en,ja`（ほかの言語は列を足す）

## 構成

```
data/              合成データの CSV（tools/make_dummy_data.py で生成）
style/             palettes.csv, labels.csv（Python と R で共通）
recipes/python/    figstyle.py と、図ごとのスクリプト
recipes/r/         theme.R と、図ごとのスクリプト
tools/             colorcheck.py, suggest_chart.py, make_dummy_data.py
docs/en, docs/ja   ノウハウ
gallery/           PNG のプレビュー（リポジトリに含める）
out/               PDF（リポジトリに含めない）
```

## ライセンス

MIT ライセンスです。[LICENSE](LICENSE) を参照してください。
