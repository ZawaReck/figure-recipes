# 小さな多数パネル：参加者ごとに 1 パネル、条件をまたいだ値を示す。
# データ：data/within_subject.csv。y 軸を自由にすると一人ひとりのパターンが見える。
# その場合はキャプションに「パネルごとに範囲が異なる」と書く。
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
    scale_x_discrete(labels = NULL) +     # 水準は凡例に示し、12 個の軸で繰り返さない
    scale_y_continuous(breaks = scales::breaks_pretty(n = 3)) +
    labs(x = NULL, y = fr_t("score", lang)) +
    guides(fill = guide_legend(override.aes = list(size = 2))) +
    theme_fr(lang) +
    theme(axis.ticks.x = element_blank(), panel.spacing = unit(2, "mm"),
          legend.justification = "center")
  fr_save(p, "17_small_multiples", lang, FR_COL_MM * 1.2, 75)
}
