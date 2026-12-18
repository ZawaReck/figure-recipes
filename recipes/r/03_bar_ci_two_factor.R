# Grouped bars with within-participant 95% CIs (Cousineau-Morey), two-factor design.
# Data: data/two_factor_within.csv (participant, factor_a, factor_b, value).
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
  dodge <- position_dodge(width = 0.8)
  p <- ggplot(s, aes(factor_a, mean, fill = factor_b)) +
    geom_col(position = dodge, width = 0.8, colour = "black", linewidth = 0.3) +
    geom_errorbar(aes(ymin = lo, ymax = hi), position = dodge, width = 0.2, linewidth = 0.3) +
    scale_fill_manual(values = fr_opaque(fr_palette("contrast2"), 0.85),
                      labels = fr_t(B, lang), name = fr_t("factor_b", lang)) +
    scale_x_discrete(labels = fr_t(A, lang)) +
    scale_y_continuous(expand = expansion(mult = c(0, 0.05))) +   # bars start at 0, no gap
    labs(x = fr_t("factor_a", lang), y = fr_t("value", lang)) +
    theme_fr(lang) + theme(legend.justification = "right")
  fr_save(p, "03_bar_ci_two_factor", lang, FR_COL_MM, 55)
}
