# 参加者内要因の箱ひげ図。参加者ごとの点と線を重ねる。
# データ：data/within_subject.csv（participant, condition, score）、long 形式。
# 設計の理由は Python 版を参照。R 固有の注意は各行に書いた。
here <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f)) else getwd()
})
source(file.path(here, "theme.R"))

ORDER <- c("A", "B", "C", "D")
# ジッターはデータ側に持たせる。2 つのレイヤーで position_jitter(seed = ) を使っても、
# レイヤーが行を見る順序が違うと同じずれにならず、線が点を外れる。
set.seed(1)
d <- read.csv(file.path(FR_DATA, "within_subject.csv")) |>
  mutate(condition = factor(condition, levels = ORDER),     # 順序はここで一度だけ決める
         x = as.integer(condition) + runif(n(), -0.07, 0.07))

for (lang in fr_langs()) {
  pal  <- setNames(fr_palette("cat4"), ORDER)          # 点
  fill <- setNames(fr_palette("cat4_light"), ORDER)    # 箱：pal に白を混ぜたものではなく、別に検査した色
  p <- ggplot(d, aes(condition, score)) +
    # 2 条件以上にいる参加者にだけ線を引く
    geom_line(data = d |> group_by(participant) |> filter(n() > 1) |> arrange(condition),
              aes(x, group = participant), colour = "#ADB4BC", linewidth = 0.25, alpha = 0.6) +
    geom_boxplot(fill = fill[levels(d$condition)], width = 0.5, outlier.shape = NA,
                 colour = "black", linewidth = 0.3, median.linewidth = 0.7) +
    # ずらすのは横方向だけ。値を縦に動かさない
    geom_point(aes(x, fill = condition), shape = 21, size = 1.1, stroke = 0.2) +
    stat_summary(fun = mean, geom = "point", shape = 23, size = 1.8,
                 fill = "white", colour = "black", stroke = 0.4) +
    scale_fill_manual(values = pal, guide = "none") +
    scale_x_discrete(labels = fr_t(ORDER, lang)) +
    labs(x = NULL, y = fr_t("score", lang)) +
    theme_fr(lang)
  fr_save(p, "01_box_within", lang, FR_COL_MM, 55)
}
