# Line with a 95% CI band: interpolate every participant onto one grid, then average.
# Data: data/timeseries.csv (participant, condition, time_s, value).
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

grid <- seq(0, 10, length.out = 201)
MIN_SHARE <- 0.3
d <- read.csv(file.path(FR_DATA, "timeseries.csv"))

g <- d |>
  group_by(condition, participant) |>
  # value first: it must still see the participant's own time_s, which the next line replaces
  reframe(value = approx(time_s, value, xout = grid, rule = 1)$y,       # NA outside own range
          time_s = grid) |>
  group_by(condition, time_s) |>
  summarise(n = sum(!is.na(value)), m = mean(value, na.rm = TRUE),
            s = sd(value, na.rm = TRUE), .groups = "drop") |>
  group_by(condition) |>
  mutate(ok = n >= MIN_SHARE * max(n),
         half = ifelse(n > 1, qt(0.975, pmax(n - 1, 1)) * s / sqrt(n), NA),
         across(c(m, half), ~ ifelse(ok, .x, NA))) |>
  ungroup()

for (lang in fr_langs()) {
  pal <- setNames(fr_palette("contrast2"), c("A", "B"))
  p <- ggplot(g, aes(time_s, m, colour = condition, fill = condition)) +
    geom_ribbon(aes(ymin = m - half, ymax = m + half), colour = NA) +
    geom_line(aes(linetype = condition), linewidth = 0.6) +   # pale bands alone fail a CVD check
    scale_colour_manual(values = pal, labels = fr_t(names(pal), lang), name = NULL) +
    scale_fill_manual(values = fr_opaque(pal, 0.3), labels = fr_t(names(pal), lang), name = NULL) +
    scale_linetype_manual(values = c(A = "solid", B = "22"), labels = fr_t(names(pal), lang), name = NULL) +
    scale_x_continuous(breaks = seq(0, 10, 2), expand = c(0, 0)) +
    labs(x = fr_t("time_s", lang), y = fr_t("value", lang)) +
    theme_fr(lang) + theme(plot.margin = margin(2, 6, 2, 2))
  fr_save(p, "08_profile_band", lang, FR_COL_MM, 50)
}
