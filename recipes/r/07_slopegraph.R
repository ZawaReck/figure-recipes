# Slopegraph: one grey line per participant, the mean in colour, the mean change labelled.
# Data: data/pre_post.csv (participant, time, value).
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

d <- read.csv(file.path(FR_DATA, "pre_post.csv")) |>
  mutate(time = factor(time, levels = c("pre", "post")))
m <- d |> group_by(time) |> summarise(value = mean(value))
delta <- diff(m$value)

for (lang in fr_langs()) {
  col <- fr_palette("contrast2")[1]
  p <- ggplot(d, aes(time, value, group = participant)) +
    geom_line(colour = "grey60", linewidth = 0.25) +
    geom_point(shape = 21, fill = "white", colour = "grey45", size = 0.8, stroke = 0.3) +
    geom_line(data = m, aes(group = 1), colour = col, linewidth = 0.9) +
    geom_point(data = m, aes(group = 1), shape = 23, fill = col, size = 2, stroke = 0.3) +
    annotate("text", x = 2.08, y = m$value[2], label = sprintf("\u0394 = %+.1f", delta),
             hjust = 0, colour = col, size = (FR_BASE_PT - 0.5) / .pt, family = fr_font(lang)) +
    scale_x_discrete(labels = fr_t(c("pre", "post"), lang), expand = expansion(add = c(0.25, 0.75))) +
    coord_cartesian(clip = "off") +
    labs(x = NULL, y = fr_t("value", lang)) +
    theme_fr(lang) + theme(axis.line.x = element_blank(), axis.ticks.x = element_blank())
  fr_save(p, "07_slopegraph", lang, FR_COL_MM * 0.5, 55)
}
