# Scatter with per-group linear fit and 95% CI; markers differ as well as colours.
# Data: data/scatter.csv (participant, group, x, y).
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

d <- read.csv(file.path(FR_DATA, "scatter.csv"))
st <- d |> group_by(group) |> summarise(r = cor(x, y), n = n())

for (lang in fr_langs()) {
  lab <- sprintf("%s (r = %.2f, n = %d)", fr_t(st$group, lang), st$r, st$n)
  pal <- setNames(fr_palette("contrast2"), st$group)
  p <- ggplot(d, aes(x, y, colour = group, fill = group, shape = group)) +
    geom_smooth(method = "lm", formula = y ~ x, linewidth = 0.5) +       # only over the data range
    geom_point(size = 1.2, colour = "black", stroke = 0.2) +
    scale_colour_manual(values = pal, labels = lab, name = NULL) +
    scale_fill_manual(values = pal, labels = lab, name = NULL) +
    scale_shape_manual(values = c(21, 24), labels = lab, name = NULL) +
    guides(colour = guide_legend(ncol = 1)) +
    labs(x = fr_t("x", lang), y = fr_t("y", lang)) +
    theme_fr(lang)
  fr_save(p, "09_scatter_fit", lang, FR_COL_MM * 0.75, 62)
}
