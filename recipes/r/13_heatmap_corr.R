# Correlation heat map, lower triangle, fixed -1..1 diverging scale centred on 0.
# Data: data/multi_measure.csv (participant, m1..m6), wide format.
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

d <- read.csv(file.path(FR_DATA, "multi_measure.csv"))
r <- cor(d[, -1])
vars <- colnames(r)
long <- as.data.frame(as.table(r)) |>
  setNames(c("a", "b", "r")) |>
  mutate(ia = match(a, vars), ib = match(b, vars)) |>
  filter(ib <= ia)

for (lang in fr_langs()) {
  long$txt <- sub("^(-?)0\\.", "\\1.", sprintf("%.2f", long$r))
  long$txt[long$ia == long$ib] <- "1"
  cols <- grDevices::colorRamp(c("#2166AC", "#F7F7F7", "#B2182B"))((long$r + 1) / 2)
  long$tc <- fr_text_on(grDevices::rgb(cols / 255))
  p <- ggplot(long, aes(ib, ia, fill = r)) +
    geom_tile(colour = "white", linewidth = 0.4) +
    geom_text(aes(label = txt, colour = tc), size = (FR_BASE_PT - 1.5) / .pt, family = fr_font(lang)) +
    scale_colour_identity() +
    scale_fill_gradient2(low = "#2166AC", mid = "#F7F7F7", high = "#B2182B", midpoint = 0,
                         limits = c(-1, 1), name = fr_t("corr_r", lang)) +
    scale_x_continuous(breaks = seq_along(vars), labels = fr_t(vars, lang), expand = c(0, 0)) +
    scale_y_reverse(breaks = seq_along(vars), labels = fr_t(vars, lang), expand = c(0, 0)) +
    coord_fixed() +
    labs(x = NULL, y = NULL) +
    theme_fr(lang) +
    theme(axis.line = element_blank(), axis.ticks = element_blank(), panel.grid = element_blank(),
          axis.text.x = element_text(angle = 45, hjust = 1), legend.position = "right",
          legend.key.height = unit(8, "mm"), legend.key.width = unit(2, "mm"))
  fr_save(p, "13_heatmap_corr", lang, FR_COL_MM * 0.8, 62)
}
