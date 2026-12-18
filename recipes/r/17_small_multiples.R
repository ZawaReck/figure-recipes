# Small multiples: one panel per participant, values across conditions.
# Data: data/within_subject.csv. Free y scales show each person's pattern;
# say "panel ranges differ" in the caption when you use them.
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

ORDER <- c("A", "B", "C", "D")
d <- read.csv(file.path(FR_DATA, "within_subject.csv")) |>
  mutate(condition = factor(condition, ORDER)) |>
  filter(participant %in% sprintf("P%02d", 1:12))

for (lang in fr_langs()) {
  pal <- setNames(fr_palette("cat4"), ORDER)
  p <- ggplot(d, aes(condition, score, group = participant)) +
    geom_line(colour = "grey60", linewidth = 0.3) +
    geom_point(aes(fill = condition), shape = 21, size = 1.2, stroke = 0.2) +
    facet_wrap(~ participant, ncol = 4, scales = "free_y") +
    scale_fill_manual(values = pal, labels = fr_t(ORDER, lang), name = NULL) +
    scale_x_discrete(labels = NULL) +     # levels in the legend, not repeated on 12 axes
    scale_y_continuous(breaks = scales::breaks_pretty(n = 3)) +
    labs(x = NULL, y = fr_t("score", lang)) +
    guides(fill = guide_legend(override.aes = list(size = 2))) +
    theme_fr(lang) +
    theme(axis.ticks.x = element_blank(), panel.spacing = unit(2, "mm"),
          legend.justification = "center")
  fr_save(p, "17_small_multiples", lang, FR_COL_MM * 1.2, 75)
}
