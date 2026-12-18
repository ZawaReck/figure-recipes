# Small integer counts: equal values are spread sideways in a fixed centred pattern,
# never moved vertically (2.1 would look like a value that cannot occur).
# Data: data/counts.csv (participant, condition, count).
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

ORDER <- c("A", "B", "C"); STEP <- 0.07
d <- read.csv(file.path(FR_DATA, "counts.csv")) |>
  mutate(condition = factor(condition, ORDER)) |>
  group_by(condition, count) |>
  mutate(x = as.integer(condition) + (row_number() - 1 - (n() - 1) / 2) * STEP) |>
  ungroup()
s <- d |> group_by(condition) |> summarise(med = median(count), mean = mean(count))

for (lang in fr_langs()) {
  pal <- setNames(fr_palette("cat4")[2:4], ORDER)
  p <- ggplot(d) +
    geom_segment(data = s, aes(x = as.integer(condition) - 0.3, xend = as.integer(condition) + 0.3,
                               y = med, yend = med), linewidth = 0.6) +
    geom_point(aes(x, count, fill = condition), shape = 21, size = 1.2, stroke = 0.2) +
    geom_point(data = s, aes(as.integer(condition) + 0.38, mean), shape = 23, fill = "white", size = 1.6) +
    scale_fill_manual(values = pal, guide = "none") +
    scale_x_continuous(breaks = seq_along(ORDER), labels = fr_tick(ORDER, lang, wrap = TRUE)) +
    scale_y_continuous(breaks = scales::breaks_pretty(), limits = c(-0.6, NA)) +   # keep 0 off the axis line
    labs(x = NULL, y = fr_t("count", lang)) +
    theme_fr(lang)
  fr_save(p, "14_count_dots", lang, FR_COL_MM * 0.6, 55)
}
