# 2 要因計画のグループ化した棒グラフ。参加者内 95% CI（Cousineau-Morey）つき。
# データ：data/two_factor_within.csv（participant, factor_a, factor_b, value）。
suppressPackageStartupMessages({
  library(figrecipes)   # remotes::install_github("ZawaReck/figure-recipes", subdir = "r/figrecipes")
  library(ggplot2)
  library(dplyr)
})

A <- c("low", "mid", "high"); B <- c("X", "Y")
d <- fr_read_data("two_factor_within.csv")
s <- fr_within_ci(d, "participant", c("factor_a", "factor_b"), "value") |>
  mutate(factor_a = factor(factor_a, A), factor_b = factor(factor_b, B))

for (lang in fr_langs()) {
  dodge <- position_dodge(width = 0.8)
  p <- ggplot(s, aes(factor_a, mean, fill = factor_b)) +
    geom_col(position = dodge, width = 0.8, colour = "black", linewidth = 0.3) +
    geom_errorbar(aes(ymin = lo, ymax = hi), position = dodge, width = 0.2, linewidth = 0.3) +
    scale_fill_manual(values = fr_opaque(fr_palette("contrast2"), 0.85),
                      labels = fr_t(B, lang), name = fr_t("factor_b", lang)) +
    scale_x_discrete(labels = fr_t(A, lang)) +
    scale_y_continuous(expand = expansion(mult = c(0, 0.05))) +   # 棒は 0 から始め、隙間を空けない
    labs(x = fr_t("factor_a", lang), y = fr_t("value", lang)) +
    theme_fr(lang) + theme(legend.justification = "right")
  fr_save(p, "03_bar_ci_two_factor", lang, FR_COL_MM, 55)
}
