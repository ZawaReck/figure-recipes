# Timeline of intervals per participant (geom_rect). The common state is grey;
# the rarer ones get hue, and the box outline keeps adjacent intervals apart.
# Data: data/events.csv (participant, state, start_s, end_s).
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

d <- read.csv(file.path(FR_DATA, "events.csv"))
people <- sort(unique(d$participant))
d <- d |> mutate(y = match(participant, rev(people)))

for (lang in fr_langs()) {
  ok <- fr_palette("okabe_ito")
  pal <- c(state1 = "grey85", state2 = ok[5], state3 = ok[1])
  p <- ggplot(d) +
    geom_rect(aes(xmin = start_s, xmax = end_s, ymin = y - 0.35, ymax = y + 0.35, fill = state),
              colour = "black", linewidth = 0.15) +
    scale_fill_manual(values = pal, labels = fr_t(names(pal), lang), name = NULL) +
    scale_y_continuous(breaks = seq_along(people), labels = rev(people), expand = c(0.02, 0)) +
    scale_x_continuous(expand = c(0, 0)) +
    labs(x = fr_t("time_s", lang), y = NULL) +
    theme_fr(lang) +
    theme(panel.grid.major.y = element_blank(), axis.line.y = element_blank(),
          axis.ticks.y = element_blank(), legend.justification = "right")
  fr_save(p, "11_timeline", lang, FR_FULL_MM * 0.8, 38)
}
