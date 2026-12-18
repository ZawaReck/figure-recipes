# 順位：各選択肢を各順位に置いた参加者の人数（1 位が左）。
# データ：data/ranking.csv（participant, option, rank）。選択肢は平均順位で並べる。
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

d <- read.csv(file.path(FR_DATA, "ranking.csv"))
k <- length(unique(d$option))
bad <- d |> group_by(participant) |> summarise(ok = identical(sort(rank), seq_len(k))) |> filter(!ok)
if (nrow(bad)) warning("dropping non-permutation rankings: ", paste(bad$participant, collapse = ", "))
d <- d |> filter(!participant %in% bad$participant)
ord <- d |> group_by(option) |> summarise(m = mean(rank)) |> arrange(desc(m)) |> pull(option)
cnt <- d |> mutate(rank = factor(rank, levels = 1:k), option = factor(option, levels = ord)) |>
  count(option, rank, .drop = FALSE)

for (lang in fr_langs()) {
  pal <- fr_palette("rank4")
  p <- ggplot(cnt, aes(n, option, fill = rank)) +
    geom_col(width = 0.7, colour = "black", linewidth = 0.25,
             position = position_stack(reverse = TRUE), show.legend = TRUE) +
    geom_text(aes(label = ifelse(n > 0, n, ""), colour = rank),
              position = position_stack(vjust = 0.5, reverse = TRUE),
              size = (FR_BASE_PT - 1) / .pt, family = fr_font(lang), show.legend = FALSE) +
    scale_fill_manual(values = pal, labels = fr_t(paste0("rank_", 1:k), lang), drop = FALSE, name = NULL) +
    scale_colour_manual(values = fr_text_on(pal), drop = FALSE, guide = "none") +
    scale_y_discrete(labels = function(x) fr_t(x, lang)) +
    scale_x_continuous(expand = c(0, 0), breaks = scales::breaks_pretty()) +
    labs(x = fr_t("n_participants", lang), y = NULL) +
    theme_fr(lang) +
    theme(panel.grid.major.y = element_blank(), axis.line.y = element_blank(),
          axis.ticks.y = element_blank(), legend.justification = "center",
          plot.margin = margin(2, 6, 2, 2))   # expand = 0 のとき、x 軸の最後のラベルが収まる余白
  fr_save(p, "10_ranking", lang, FR_COL_MM, 42)
}
