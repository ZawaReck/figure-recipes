# Box plot for a within-participant factor, with each participant's points and lines.
# Data: data/within_subject.csv (participant, condition, score), long format.
# See the Python version for the reasoning; the R specifics are noted inline.
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

ORDER <- c("A", "B", "C", "D")
# Jitter is stored in the data. position_jitter(seed = ) in two layers does NOT
# give the same offsets when the layers see rows in a different order, so the
# lines would miss the points.
set.seed(1)
d <- read.csv(file.path(FR_DATA, "within_subject.csv")) |>
  mutate(condition = factor(condition, levels = ORDER),     # fix the order once
         x = as.integer(condition) + runif(n(), -0.07, 0.07))

for (lang in fr_langs()) {
  pal  <- setNames(fr_palette("cat4"), ORDER)          # points
  fill <- setNames(fr_palette("cat4_light"), ORDER)    # boxes: checked separately, not pal + white
  p <- ggplot(d, aes(condition, score)) +
    # lines only for participants seen in 2+ conditions
    geom_line(data = d |> group_by(participant) |> filter(n() > 1) |> arrange(condition),
              aes(x, group = participant), colour = "#ADB4BC", linewidth = 0.25, alpha = 0.6) +
    geom_boxplot(fill = fill[levels(d$condition)], width = 0.5, outlier.shape = NA,
                 colour = "black", linewidth = 0.3, median.linewidth = 0.7) +
    # horizontal offset only: never move a value vertically
    geom_point(aes(x, fill = condition), shape = 21, size = 1.1, stroke = 0.2) +
    stat_summary(fun = mean, geom = "point", shape = 23, size = 1.8,
                 fill = "white", colour = "black", stroke = 0.4) +
    scale_fill_manual(values = pal, guide = "none") +
    scale_x_discrete(labels = fr_t(ORDER, lang)) +
    labs(x = NULL, y = fr_t("score", lang)) +
    theme_fr(lang)
  fr_save(p, "01_box_within", lang, FR_COL_MM, 55)
}
