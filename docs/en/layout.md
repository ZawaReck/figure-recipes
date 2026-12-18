# Layout, annotation and a pre-submission checklist

[日本語](../ja/layout.md)

## Size: decide it from the page, then never scale

- Set the figure width to the real column or text width of the target
  layout (`COL_W` = 84 mm, `FULL_W` = 172 mm in `figrecipes.style`; `FR_COL_MM`,
  `FR_FULL_MM` in the R package). In LaTeX, measure `\linewidth` and use it.
- Include the figure at 100 % (`\includegraphics{fig.pdf}` without `width=`).
  A 7 pt label then prints as 7 pt, and all figures share one text size.
- Figure text 1–2 pt smaller than the body text (6–8 pt for a 9–10 pt body).
- Keep heights low (40–60 mm per row of panels): a figure that is taller than
  it needs to be pushes the text it supports to the next page.
- To make several figures line up, fix the *axes* height in inches
  (`subplots_adjust` with margins in inches) instead of the figure height, so
  tick spacing is identical across figures.

## Saving

- Vector PDF for the paper, PNG (200–300 dpi) for slides and previews.
- `bbox_inches="tight", pad_inches=0.02` in matplotlib. If the width must stay
  exactly the column width, trim only top and bottom (crop the bounding box
  yourself) rather than letting tight bbox change the width.
- No title inside the figure. The caption carries the title, *n*, what the
  box / whiskers / error bars are, and what the significance marks mean.

## Axes and scales

- Start bars at zero. Points and lines need not.
- Let the axis cover the scale, not more: a 1–7 scale shows 1–7. When
  annotations need room above, extend `ylim` but keep ticks within the scale
  (`fs.keep_ticks_within(ax, 1, 7)`).
- Make the top tick the smallest one that contains all data and error bars;
  avoid an empty band at the top.
- A value of exactly 0 hides under the x axis line. Leave a little room below
  (e.g. `ylim(-0.6, ...)` for counts, `(-3, 103)` for percent).
- Use the scale you analysed on (log axis for log-analysed durations), with
  tick labels in the original units.
- Light horizontal grid lines behind the data (`set_axisbelow(True)`); no
  vertical grid on a categorical x.

## Points and jitter

- Fix the random seed for jitter so the figure is reproducible.
- **Jitter horizontally only.** Moving a value vertically draws a value that
  does not exist; for integer scales (Likert, counts) spread ties sideways
  in a deterministic centred pattern instead (recipe 14).
- In ggplot2, `position_jitter(seed = 1)` in two layers does **not** give
  the same offsets when the layers see rows in different orders (for
  example after `group_by`). Store the jittered x in the data and use it in
  every layer (recipe 01, R).
- Draw in this order: individual lines → boxes → individual points → summary
  marks (mean diamond).
- Do not let the box plot draw outliers when every point is drawn anyway
  (`showfliers=False`, `outlier.shape = NA`). Hiding outliers is a display
  choice; the statistics stay the same.

## Significance marks

- Draw only the comparisons you tested and that survived correction, and say
  which test and correction in the caption.
- A thin line with small square ends reads cleanly. Brackets with long
  vertical legs add clutter.
- Stack levels greedily: shortest span first; two comparisons share a level
  when their x ranges do not overlap (`fs.assign_levels`).
- Give gaps in inches (or mm), not data units, so the spacing is the same in
  every panel (`fs.sig_bars`).
- Read the comparisons from the statistics output file rather than typing
  them, so the figure and the text cannot disagree.

## Legends and labels

- Label directly when you can (text next to the line or bar end). Otherwise
  one legend, outside the data area: above the axes, in one row, or at the
  right.
- No frame around the legend.
- When the x axis already names the levels, the legend is redundant.
- In a grid of small panels, do not repeat level names on every axis: put one
  shared legend above the grid.
- Keep the code's identifiers apart from the printed names: an `ORDER`
  constant fixes the order, the labels table (`style/labels.csv`) gives the
  printed text.
- Split long category names over two lines and centre them vertically.

## Multi-panel figures

- Share the y axis when the panels show the same measure (`sharey=True`,
  `facet_*(scales = "fixed")`); say so when they do not.
- Panel tags "(a) …" left-aligned with the y tick labels, not the axes edge.
- One x label for the whole figure (`fig.supxlabel`) when the panels share it.
- Leave enough horizontal padding (`w_pad`) that the last tick label of one
  panel does not touch the first of the next.
- In matplotlib, passing `gridspec_kw` to `plt.subplots` can stop
  `tight_layout` from working; use `subplots_adjust` with explicit margins
  in that case.

## Reading data safely

- `pd.read_csv(..., keep_default_na=False, na_values=[""])` when a column can
  contain the text "None" or "NA" as a real answer.
- Check the input before plotting: missing or duplicated cells, rankings that
  are not permutations, levels that are not in `ORDER`. Warn and drop rather
  than draw something wrong.

## Checklist before submission

- [ ] Width equals the column/text width; included at 100 %.
- [ ] Text 6–8 pt, sans-serif, the same in every figure.
- [ ] Fonts embedded; no Type 3 (`pdffonts`).
- [ ] Palette passes `figrecipes check-colors` (in R: `fr_check_colors()`) in the subset you use; colour is
      never the only cue.
- [ ] Readable in greyscale.
- [ ] Axis labels with units; tick labels not overlapping (check the
      English *and* Japanese version if you publish both).
- [ ] Caption says what the error bars are, *n*, and what the marks mean.
- [ ] Significance marks match the statistics output.
- [ ] Category order and colours are the same in every figure.
- [ ] The script regenerates the figure from the data with one command.
