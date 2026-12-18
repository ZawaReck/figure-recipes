# figure-recipes

[日本語](README.md)

Sample code and how-to notes for **paper-quality statistical figures** in
Python (matplotlib) and R (ggplot2):

- **Recipes** for the charts that come up again and again in experiments with
  participants: within-participant box plots, Likert bars, rankings,
  interaction plots, profiles with bands, timelines, and more.
- **Choosing a chart from the data**: written rules, and a script that reads
  a CSV and suggests a recipe with its reasons.
- **Colour-vision checks**: a script that simulates protan / deutan / tritan
  vision and measures every colour pair (CIEDE2000), plus a set of palettes
  that pass it, and a few common ones that do not.
- **Japanese and English** labels from one table; every recipe writes both.
- **Synthetic data** for every recipe, generated with a fixed seed.

All data in this repository is made up. Nothing here comes from a real study.

## Quick start

```bash
git clone https://github.com/ZawaReck/figure-recipes.git
cd figure-recipes
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make all            # data -> Python figures -> R figures -> colour check
```

Or one recipe at a time:

```bash
cd recipes/python && ../../.venv/bin/python 01_box_within.py --lang ja
cd recipes/r && Rscript 01_box_within.R --lang=en
```

PDFs go to `out/<lang>/<python|r>/`, PNG previews to `gallery/<lang>/<python|r>/`.

R needs `ggplot2`, `dplyr`, `tidyr` and `scales` (`colorspace` optional, to
cross-check the colour simulation). Japanese output needs a Japanese font;
see [fonts](docs/en/fonts.md).

## Which chart?

```bash
python tools/suggest_chart.py data/within_subject.csv --y score --x condition --lang en
# Recommended: 01_box_within  -  Box + points + lines, within-participant
#   Alternative: 04_interaction  -  Interaction plot (means + CI lines)
# Why:
#   - continuous measure
#   - 'participant' appears in several levels of 'condition': within-participant
```

The rules behind it, and when to overrule it: [choosing a chart](docs/en/choosing-a-chart.md).

## Is my palette colour-blind safe?

```bash
python tools/colorcheck.py "#E69F00,#56B4E9,#009E73" --preview check.png --lang en
```

What it measures, the thresholds, and what to do when a pair fails:
[colour](docs/en/color.md). Cross-check by hand with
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

## Using it in your own project

Copy `style/` and either `recipes/python/figstyle.py` or `recipes/r/theme.R`,
then start from the recipe closest to your data. Change colours and labels in
the CSV files, not in the scripts:

- `style/palettes.csv`: `palette,kind,index,hex,note`
- `style/labels.csv`: `key,en,ja` (add a column for another language)

## Layout

```
data/              synthetic CSVs (tools/make_dummy_data.py)
style/             palettes.csv, labels.csv - shared by Python and R
recipes/python/    figstyle.py + one script per chart
recipes/r/         theme.R + one script per chart
tools/             colorcheck.py, suggest_chart.py, make_dummy_data.py
docs/en, docs/ja   how-to notes
gallery/           PNG previews (committed)
out/               PDFs (not committed)
```

## License

MIT. See [LICENSE](LICENSE).
