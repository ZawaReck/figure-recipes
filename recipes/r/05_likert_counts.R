# リッカートの回答を人数の積み上げ横棒で示す。項目ごとに 1 ファセット。
# データ：data/likert.csv（participant, condition, item, response 1-7）。
#
# - response は 7 水準すべてを持つ factor にする。こうすると使われなかった値も色を保ち、
#   凡例にも出る。ggplot2 3.5 以降は drop = FALSE に加えて show.legend = TRUE も必要。
# - position_stack(reverse = TRUE) で 1 を左に置く。
# - どの行も n が同じなら割合ではなく人数で示し、n はキャプションに書く。
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

ITEMS <- paste0("Q", 1:5); CONDS <- c("A", "B", "C")
d <- read.csv(file.path(FR_DATA, "likert.csv")) |>
  mutate(response  = factor(response, levels = 1:7),
         condition = factor(condition, levels = rev(CONDS)),     # 最初の条件を一番上に
         item      = factor(item, levels = ITEMS)) |>
  count(item, condition, response, .drop = FALSE)

for (lang in fr_langs()) {
  lab <- as.character(1:7)
  lab[c(1, 4, 7)] <- fr_t(c("likert_1", "likert_4", "likert_7"), lang)
  p <- ggplot(d, aes(n, condition, fill = response)) +
    geom_col(width = 0.7, colour = "white", linewidth = 0.25,
             position = position_stack(reverse = TRUE), show.legend = TRUE) +
    geom_text(aes(label = ifelse(n >= 3, n, ""), colour = response),
              position = position_stack(vjust = 0.5, reverse = TRUE),
              size = (FR_BASE_PT - 1.5) / .pt, family = fr_font(lang), show.legend = FALSE) +
    facet_grid(item ~ ., labeller = as_labeller(setNames(fr_t(ITEMS, lang), ITEMS)),
               switch = "y") +
    scale_fill_manual(values = fr_palette("likert7"), labels = lab, drop = FALSE, name = NULL) +
    scale_colour_manual(values = fr_text_on(fr_palette("likert7")), drop = FALSE, guide = "none") +
    scale_y_discrete(labels = setNames(fr_t(CONDS, lang), CONDS)) +
    scale_x_continuous(expand = c(0, 0)) +
    guides(fill = guide_legend(nrow = 1)) +
    labs(x = fr_t("n_participants", lang), y = NULL) +
    theme_fr(lang) +
    theme(panel.grid.major.y = element_blank(),
          panel.grid.major.x = element_line(colour = "grey85", linewidth = 0.25),
          axis.line.y = element_blank(), axis.ticks.y = element_blank(),
          strip.placement = "outside", strip.text.y.left = element_text(angle = 0, hjust = 1),
          legend.justification = "center", legend.key.spacing.x = unit(1.5, "mm"),
          panel.spacing.y = unit(1.2, "mm"))
  fr_save(p, "05_likert_counts", lang, FR_FULL_MM * 0.75, 85)
}
