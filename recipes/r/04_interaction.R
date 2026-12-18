# Interaction plot: means and within-participant CIs, one line per level.
# Data: data/two_factor_within.csv. Open vs filled markers keep levels apart in greyscale.
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

A <- c("low", "mid", "high"); B <- c("X", "Y")
d <- read.csv(file.path(FR_DATA, "two_factor_within.csv"))
s <- fr_within_ci(d, "participant", c("factor_a", "factor_b"), "value") |>
  mutate(factor_a = factor(factor_a, A), factor_b = factor(factor_b, B))

for (lang in fr_langs()) {
  dodge <- position_dodge(width = 0.12)
  p <- ggplot(s, aes(factor_a, mean, colour = factor_b, group = factor_b)) +
    geom_line(position = dodge, linewidth = 0.5) +
    geom_errorbar(aes(ymin = lo, ymax = hi), position = dodge, width = 0, linewidth = 0.35) +
    geom_point(aes(shape = factor_b), position = dodge, size = 1.6, fill = "white", stroke = 0.5) +
    scale_colour_manual(values = fr_palette("contrast2"), labels = fr_t(B, lang),
                        name = fr_t("factor_b", lang)) +
    scale_shape_manual(values = c(21, 15), labels = fr_t(B, lang), name = fr_t("factor_b", lang)) +
    scale_x_discrete(labels = fr_t(A, lang)) +
    labs(x = fr_t("factor_a", lang), y = fr_t("value", lang)) +
    theme_fr(lang)
  fr_save(p, "04_interaction", lang, FR_COL_MM * 0.75, 55)
}
