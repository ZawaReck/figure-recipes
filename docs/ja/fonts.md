# フォント・日本語・PDF 出力

[English](../en/fonts.md)

どのレシピも `--lang en|ja|both` で言語を切り替えられます。図に出す文字列は `style/labels.csv`（列は `key,en,ja`）から読むので、言語を増やすときは列を 1 つ足すだけです。

## どのフォントを使うか

| 環境 | 日本語 | 英語 |
|---|---|---|
| macOS | ヒラギノ角ゴシック（Hiragino Sans、標準で入っている） | Helvetica |
| Linux | Noto Sans CJK JP（`fonts-noto-cjk`）または IPAex ゴシック | Liberation Sans / DejaVu Sans |
| Windows | 游ゴシック / BIZ UDP ゴシック | Arial |

Python は、`figrecipes.style`（`src/figrecipes/style.py`）の `JA_FONTS` / `EN_FONTS` のうち、最初に見つかったものを使います。R は R パッケージ（`r/figrecipes/R/style.R`）の `fr_font()` で選び、`options(figrecipes.font_ja = "IPAexGothic")` で上書きできます。

図にはゴシック体を使います。明朝体の細い横画は、小さい文字だと印刷やプロジェクタでかすれます。

## matplotlib

```python
plt.rcParams.update({
    "font.family": ["Hiragino Sans", "Helvetica"],  # 日本語フォントを先に、欧文を予備に
    "pdf.fonttype": 42,          # フォントをそのまま埋め込む。既定値（3）だと Type 3 に変換され、
    "ps.fonttype": 42,           # 投稿先に拒否されることがあるうえ、文字としてコピーもできない
    "axes.unicode_minus": False, # U+2212 を持たない日本語フォントが多く、豆腐（□）になる
    "mathtext.fontset": "custom",
    "mathtext.rm": "Hiragino Sans",
    "mathtext.it": "Arial:italic",   # ヒラギノにイタリックはないので、$p$, $r$, $n$ は Arial で
})
```

- macOS では、`/System/Library/Fonts` の `.ttc` が matplotlib に登録されないことがあります。`figrecipes.style` は `font_manager.fontManager.addfont()` で明示的に登録しています。新しく入れたフォントが見つからないときは、フォントキャッシュ（`~/.matplotlib/fontlist-*.json`）を削除してから実行し直してください。
- W3 のファイルを読むと「Failed to find font weight normal」というメッセージが出ますが、無害です。`matplotlib.font_manager` と `fontTools` のログレベルを上げて抑えています。

## R / ggplot2

```r
ggsave("fig.pdf", p, device = cairo_pdf, width = 84, height = 55, units = "mm")
ggsave("fig.png", p, device = "png", type = "cairo", dpi = 200, ...)
```

- **文字の幅を測る処理は、すべて Cairo の装置で行います。**
  - 既定の `pdf()` 装置は、PostScript のフォントデータベースで文字幅を測りますが、そこにヒラギノはありません。すると文字幅が代替フォントで計算されるので、幅がずれて文字が重なり、ラベルごとに警告が出て、不要な `Rplots.pdf` もできます。
  - 描く前にレイアウトを計算する処理も同じです。`ggplotGrob()`、`grid::grobWidth()`、gtable での計算、`cowplot::plot_grid()` が該当します。
  - cowplot は独自の null device の上で grob を作り、その既定は `pdf(NULL)` です。次のように差し替えます。
  ```r
  cowplot::set_null_device(function(width, height)
    cairo_pdf(tempfile(fileext = ".pdf"), width = width, height = height, family = font))
  ```
- 文字幅を測ってから図の高さを決める場合は、2 回描くことになります。まず Cairo の装置を開いて測り、閉じてから、計算した高さで本番の装置を開きます。
- **太字**：`fontface = "bold"` を指定しても、ヒラギノは W3 のままです。ウェイトはファミリ名で指定します：`family = "Hiragino Sans W6"`（`fr_font(lang, bold = TRUE)`）。
- **統計記号のイタリック**：ヒラギノにはイタリックがありません。plotmath のラベルだけ欧文フォントにします。例：`annotate("text", label = "italic(p) < .05", parse = TRUE, family = "Arial")`。
- viewport の中で文字幅を測ったあとは、`grid.newpage()` の前に `grid::upViewport(0)` で外へ出ます。そうしないと、1 ページ目が白紙になります。
- サンドボックスなどで fontconfig がキャッシュについて警告するときは、置き場所を変えます：`Sys.setenv(XDG_CACHE_HOME = file.path(tempdir(), "fontconfig-cache"))`。

## 日本語のラベルについて

- 和文は全角で幅が広いので、英語では収まった水準名が日本語ではぶつかることがあります。逆も起こります。たとえば「Condition A」は「条件 A」よりずっと長くなります。`fs.tick_labels(keys, lang, wrap=True)` / `fr_tick(keys, lang, wrap = TRUE)` は、英語のラベルを最初の空白で改行します。文字を小さくしたり回転させたりするより、改行のほうが読みやすくなります。
- 単位は全角の括弧でくくると、日本語として自然に読めます：「反応時間（ms）」。単位そのものの文字は半角のままにします。
- 和文と欧文・数字の間に半角スペースを入れるかどうかは、1 枚の図の中で統一します（「条件 A」「1 位」）。
- y 軸の日本語ラベルを 90° 回転させると、横倒しで読みにくくなります。2〜4 文字の短いラベルなら、軸の上に横書きで置く方法もあります。

## PDF の確認

```bash
pdffonts out/python/ja/01_box_within.pdf
```

すべてのフォントで `emb` が `yes` であり、`Type 3` が 1 つもないことを確かめます。ヒラギノは OpenType（CFF）のフォントなので、`CID Type 0C` と表示されますが、それで問題ありません。
