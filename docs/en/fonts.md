# Fonts, Japanese text and PDF output

[日本語](../ja/fonts.md)

Every recipe takes `--lang en|ja|both`. Labels come from `style/labels.csv`
(`key,en,ja`), so adding a language is adding a column.

## Which font

| Platform | Japanese | English |
|---|---|---|
| macOS | Hiragino Sans (built in) | Helvetica |
| Linux | Noto Sans CJK JP (`fonts-noto-cjk`) or IPAexGothic | Liberation Sans / DejaVu Sans |
| Windows | Yu Gothic / BIZ UDPGothic | Arial |

Python picks the first available font from `JA_FONTS` / `EN_FONTS` in
`figrecipes.style` (`src/figrecipes/style.py`). R uses `fr_font()` in the R package (`r/figrecipes/R/style.R`);
override it with `options(figrecipes.font_ja = "IPAexGothic")`.

Use a sans-serif (gothic) font in figures. Small Mincho strokes break up
in print and on projectors.

## matplotlib

```python
plt.rcParams.update({
    "font.family": ["Hiragino Sans", "Helvetica"],  # Japanese first, Latin fallback
    "pdf.fonttype": 42,          # embed the font itself. The default (3) converts to Type 3,
    "ps.fonttype": 42,           # which many journals reject and which do not copy as text
    "axes.unicode_minus": False, # many Japanese fonts lack U+2212 and print a box
    "mathtext.fontset": "custom",
    "mathtext.rm": "Hiragino Sans",
    "mathtext.it": "Arial:italic",   # Hiragino has no italic: borrow one for $p$, $r$, $n$
})
```

- On macOS, matplotlib does not always index the `.ttc` files in
  `/System/Library/Fonts`. `figrecipes.style` registers them with
  `font_manager.fontManager.addfont()`. If a new font is not found, delete
  the font cache (`~/.matplotlib/fontlist-*.json`) and run again.
- The harmless "Failed to find font weight normal" messages from W3 files
  are silenced by raising the `matplotlib.font_manager` / `fontTools` log
  level.

## R / ggplot2

```r
ggsave("fig.pdf", p, device = cairo_pdf, width = 84, height = 55, units = "mm")
ggsave("fig.png", p, device = "png", type = "cairo", dpi = 200, ...)
```

- **Use Cairo devices for every step that measures text.** The default
  `pdf()` device measures text with the PostScript font database, which has
  no Hiragino. Labels are then sized with a fallback font, so widths are
  wrong and text overlaps, R warns once per label, and a stray `Rplots.pdf`
  appears. This also applies to anything that lays out before drawing:
  `ggplotGrob()`, `grid::grobWidth()`, gtable arithmetic, and
  `cowplot::plot_grid()`. cowplot builds grobs on its own null device, which
  is `pdf(NULL)` by default; replace it:
  ```r
  cowplot::set_null_device(function(width, height)
    cairo_pdf(tempfile(fileext = ".pdf"), width = width, height = height, family = font))
  ```
- If you measure text first and then decide the figure height, you have to
  draw twice: open a Cairo device, measure, close it, then open the real
  one with the computed height.
- **Bold**: `fontface = "bold"` keeps Hiragino at W3. Ask for the weight by
  family name: `family = "Hiragino Sans W6"` (`fr_font(lang, bold = TRUE)`).
- **Italic statistics symbols**: Hiragino has no italic. Use a Latin font
  for the plotmath label only, e.g. `annotate("text", label = "italic(p) < .05",
  parse = TRUE, family = "Arial")`.
- After measuring inside a viewport, return with `grid::upViewport(0)` before
  `grid.newpage()`; otherwise you get a blank first page.
- If fontconfig complains about its cache in a sandbox, point it elsewhere:
  `Sys.setenv(XDG_CACHE_HOME = file.path(tempdir(), "fontconfig-cache"))`.

## Japanese labels in particular

- Japanese glyphs are wide and full-width. Level names that fit in English
  can collide in Japanese, and the other way round: "Condition A" is much
  longer than 「条件 A」. `fs.tick_labels(keys, lang, wrap=True)` /
  `fr_tick(keys, lang, wrap = TRUE)` break English labels at the first space.
  Prefer this to shrinking or rotating text.
- Units in full-width parentheses read naturally in Japanese:
  「反応時間（ms）」. Keep the unit's own letters half-width.
- Keep half-width spaces between Japanese and Latin letters or digits
  consistent within a figure (「条件 A」, 「1 位」).
- A rotated vertical Japanese y label reads sideways. Short labels (two to
  four characters) can stay horizontal above the axis instead.

## Checking a PDF

```bash
pdffonts out/python/ja/01_box_within.pdf
```

Every font should say `emb yes`, and none should be `Type 3`. Hiragino is
an OpenType/CFF font, so it appears as `CID Type 0C`; that is fine.
