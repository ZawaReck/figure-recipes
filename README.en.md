# figure-recipes

[日本語](README.md)

Recipes and how-to notes for **paper-quality statistical figures** in
Python (matplotlib) and R (ggplot2). Install it as a Python or R package and
copy the recipes you need into your project.

- **Recipes** for the charts that come up again and again in experiments with
  participants: within-participant box plots, Likert bars, rankings,
  interaction plots, profiles with bands, timelines, and more.
- **Choosing a chart from the data**: reads a CSV and suggests a recipe with
  its reasons; the rules are also written down.
- **Colour-vision checks**: simulates protan / deutan / tritan vision and
  measures every colour pair (CIEDE2000), with palettes that pass it and a few
  common ones that do not.
- **Japanese and English** labels from one table; every recipe writes both.
- **Synthetic data** for every recipe, generated with a fixed seed.

All data in this repository is made up. Nothing here comes from a real study.

## Using it in your own project

### Python

```bash
pip install "figrecipes @ git+https://github.com/ZawaReck/figure-recipes"

figrecipes suggest my.csv --y score --x condition --lang en   # 1. which chart fits the data
figrecipes add 01 --lang en                                   # 2. copy the recipe + sample data into figures/
python figures/01_box_within.py --data my.csv --lang en        # 3. draw your data -> figures/out/en/
```

### R

```r
install.packages("remotes")   # once
remotes::install_github("ZawaReck/figure-recipes", subdir = "r/figrecipes")

figrecipes::fr_add_recipe("01", lang = "en")        # copy the recipe + sample data into figures/
```

```bash
Rscript figures/01_box_within.R --data=my.csv --lang=en   # draw your data -> figures/out/en/
```

Then edit the column names, `ORDER` (level order) and label keys in the copied
recipe to match your data. Without `--data` it draws the sample data, so you
can see the shape first. Without `--lang` it writes both languages.

`figures/CLAUDE.md` is copied along with the recipes. It holds the figure rules
(colour-vision check, checking both languages, error bars, fonts, ...), and
[Claude Code](https://claude.com/claude-code) follows them when it makes or
edits figures there. Edit it as you like (later `add` calls do not overwrite
it); skip it with `--no-claude` (R: `claude = FALSE`) or just delete it. The
rules are written in Japanese.

To change colours or text, run `figrecipes init-style` (R:
`figrecipes::fr_init_style()`). It creates `figures/style/palettes.csv` and
`labels.csv`; keep and edit only the rows you want to change. Only the palette
names and label keys listed there replace the bundled ones. Run the
colour-vision check after changing colours.

| Task | Python | R |
|---|---|---|
| List recipes | `figrecipes list` | `fr_list_recipes()` |
| Copy recipes | `figrecipes add 01 05` | `fr_add_recipe(c("01", "05"))` |
| Change colours / labels | `figrecipes init-style` | `fr_init_style()` |
| Suggest a chart | `figrecipes suggest my.csv --y ... --x ...` | (use the Python one) |
| Colour-vision check | `figrecipes check-colors cat4` | `fr_check_colors("cat4")` |
| English messages | `--lang en` | `lang = "en"` |

Japanese output needs a Japanese font (macOS has one built in); see
[Fonts](docs/en/fonts.md).

## Which chart?

```bash
figrecipes suggest data/within_subject.csv --y score --x condition --lang en
# Recommended: 01_box_within  -  Box + points + lines, within-participant
#   Alternative: 04_interaction  -  Interaction plot (means + CI lines)
# Why:
#   - continuous measure
#   - 'participant' appears in several levels of 'condition': within-participant
```

The rules, and when not to follow them, are in
[Choosing a chart](docs/en/choosing-a-chart.md).

## Is my palette colour-blind safe?

```bash
figrecipes check-colors "#E69F00,#56B4E9,#009E73" --preview check.png --lang en
```

What is measured, the thresholds, and what to do about a FAIL are in
[Colour](docs/en/color.md). Also check by hand with
[Adobe Color's accessibility tool](https://color.adobe.com/create/color-accessibility).

## Gallery

<!-- gallery:start -->
| | Figure | Python | R |
|---|---|---|---|
| <img src="gallery/en/python/01_box_within.png" width="260"> | **01** Within-participant box plot + lines | [`01_box_within.py`](recipes/python/01_box_within.py) | [`01_box_within.R`](recipes/r/01_box_within.R) |
| <img src="gallery/en/python/02_violin_between.png" width="260"> | **02** Between groups, log axis | [`02_violin_between.py`](recipes/python/02_violin_between.py) | – |
| <img src="gallery/en/python/03_bar_ci_two_factor.png" width="260"> | **03** Two factors, bars + within CI | [`03_bar_ci_two_factor.py`](recipes/python/03_bar_ci_two_factor.py) | [`03_bar_ci_two_factor.R`](recipes/r/03_bar_ci_two_factor.R) |
| <img src="gallery/en/python/04_interaction.png" width="260"> | **04** Interaction plot | [`04_interaction.py`](recipes/python/04_interaction.py) | [`04_interaction.R`](recipes/r/04_interaction.R) |
| <img src="gallery/en/r/05_likert_counts.png" width="260"> | **05** Likert, counts by item | – | [`05_likert_counts.R`](recipes/r/05_likert_counts.R) |
| <img src="gallery/en/python/05_likert_diverging.png" width="260"> | **05** Likert, diverging | [`05_likert.py`](recipes/python/05_likert.py) | – |
| <img src="gallery/en/python/05_likert_stacked.png" width="260"> | **05** Likert, 100 % stacked | [`05_likert.py`](recipes/python/05_likert.py) | – |
| <img src="gallery/en/python/06_proportion_bar.png" width="260"> | **06** Proportion near the ceiling | [`06_proportion_bar.py`](recipes/python/06_proportion_bar.py) | – |
| <img src="gallery/en/python/07_slopegraph.png" width="260"> | **07** Slopegraph | [`07_slopegraph.py`](recipes/python/07_slopegraph.py) | [`07_slopegraph.R`](recipes/r/07_slopegraph.R) |
| <img src="gallery/en/python/08_profile_band.png" width="260"> | **08** Line + CI band | [`08_profile_band.py`](recipes/python/08_profile_band.py) | [`08_profile_band.R`](recipes/r/08_profile_band.R) |
| <img src="gallery/en/python/09_scatter_fit.png" width="260"> | **09** Scatter + fit | [`09_scatter_fit.py`](recipes/python/09_scatter_fit.py) | [`09_scatter_fit.R`](recipes/r/09_scatter_fit.R) |
| <img src="gallery/en/python/10_ranking.png" width="260"> | **10** Rank distribution | [`10_ranking.py`](recipes/python/10_ranking.py) | [`10_ranking.R`](recipes/r/10_ranking.R) |
| <img src="gallery/en/python/11_timeline.png" width="260"> | **11** Timeline of intervals | [`11_timeline.py`](recipes/python/11_timeline.py) | [`11_timeline.R`](recipes/r/11_timeline.R) |
| <img src="gallery/en/python/12_signed_dot.png" width="260"> | **12** Signed change around 0 | [`12_signed_dot.py`](recipes/python/12_signed_dot.py) | – |
| <img src="gallery/en/python/13_heatmap_corr.png" width="260"> | **13** Correlation heat map | [`13_heatmap_corr.py`](recipes/python/13_heatmap_corr.py) | [`13_heatmap_corr.R`](recipes/r/13_heatmap_corr.R) |
| <img src="gallery/en/python/14_count_dots.png" width="260"> | **14** Small counts, ties spread sideways | [`14_count_dots.py`](recipes/python/14_count_dots.py) | [`14_count_dots.R`](recipes/r/14_count_dots.R) |
| <img src="gallery/en/python/15_histogram.png" width="260"> | **15** Step histograms | [`15_histogram.py`](recipes/python/15_histogram.py) | – |
| <img src="gallery/en/python/16_composition.png" width="260"> | **16** Composition, 100 % stacked | [`16_composition.py`](recipes/python/16_composition.py) | – |
| <img src="gallery/en/r/17_small_multiples.png" width="260"> | **17** One panel per participant | – | [`17_small_multiples.R`](recipes/r/17_small_multiples.R) |
<!-- gallery:end -->

## Documentation

| | |
|---|---|
| [Choosing a chart](docs/en/choosing-a-chart.md) | From the kind of data to the chart; which error bar |
| [Colour](docs/en/color.md) | CVD simulation, thresholds, palettes, lessons |
| [Fonts](docs/en/fonts.md) | Japanese fonts in matplotlib and R, PDF embedding, Cairo pitfalls |
| [Layout](docs/en/layout.md) | Sizes, axes, jitter, significance bars, legends, checklist |
| [Data](data/README.md) | The synthetic datasets and their columns |

## Developing this repository

```bash
git clone https://github.com/ZawaReck/figure-recipes.git
cd figure-recipes
make setup          # create .venv and install figrecipes in editable mode
make all            # data -> Python figures -> R figures -> colour check -> gallery
make check-sync     # the files copied into the R package match their sources
```

```
style/             palettes.csv, labels.csv (source of truth, shared by Python and R)
data/              synthetic CSVs (generated by tools/make_dummy_data.py)
recipes/python/    Python recipes (source of truth)
recipes/r/         R recipes (source of truth)
src/figrecipes/    Python package (style.py, cli.py, suggest.py, colorcheck.py)
r/figrecipes/      R package (inst/ is copied from the sources by make sync-r)
tools/             make_dummy_data.py, update_readme_gallery.py
docs/ja, docs/en   how-to notes
gallery/           PNG previews (committed)
```

The Python package pulls in `style/`, `data/` and `recipes/python/` at build
time. An R package cannot refer to files outside its own directory, so
`make sync-r` copies them into `r/figrecipes/inst/`.

## License

MIT. See [LICENSE](LICENSE).
