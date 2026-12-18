# ggplot2 レシピで共通に使うスタイル。
#
# どのレシピも次の形で始まる。
#
#   library(figrecipes); library(ggplot2); library(dplyr)
#   d <- fr_read_data("within_subject.csv")
#   for (lang in fr_langs()) { ...; fr_save(p, "name", lang, w_mm, h_mm) }
#
# パレットとラベルは同梱の CSV（inst/extdata/style/）から読む。自分のプロジェクトで
# 変えるときは fr_init_style() でスクリプトの隣に style/ を作る。そこに書いた
# パレット名・ラベルのキーだけが、同梱の定義を上書きする。

# ------------------------------------------------------------------ 実行時の引数と場所
.fr_args <- function() commandArgs(trailingOnly = TRUE)

.fr_arg <- function(name) {
  a <- .fr_args()
  v <- sub(paste0("^--", name, "="), "", a[grepl(paste0("^--", name, "="), a)])
  if (length(v)) v[[1]] else NULL
}

# 実行中のスクリプトのディレクトリ（Rscript で実行していなければ作業ディレクトリ）。
.fr_script_dir <- function() {
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f[[1]])) else getwd()
}

.fr_ext <- function(...) {
  p <- system.file("extdata", ..., package = "figrecipes")
  if (!nzchar(p)) stop("figrecipes: missing bundled file: ", file.path(...))
  p
}

# 上書き用の palettes.csv / labels.csv を置くディレクトリ。
# 環境変数 FIGRECIPES_STYLE、なければスクリプトの隣の style/。
.fr_user_style <- function() {
  env <- Sys.getenv("FIGRECIPES_STYLE")
  if (nzchar(env)) return(env)
  d <- file.path(.fr_script_dir(), "style")
  if (dir.exists(d)) d else NULL
}

.fr_read <- function(path) read.csv(path, stringsAsFactors = FALSE, encoding = "UTF-8",
                                     fileEncoding = "UTF-8")

.fr_cache <- new.env(parent = emptyenv())

.fr_tables <- function() {
  user <- .fr_user_style()
  key <- if (is.null(user)) "" else user
  if (!is.null(.fr_cache$key) && identical(.fr_cache$key, key)) return(.fr_cache$tables)
  pal <- .fr_read(.fr_ext("style", "palettes.csv"))
  lab <- .fr_read(.fr_ext("style", "labels.csv"))
  if (!is.null(user)) {
    up <- file.path(user, "palettes.csv")
    if (file.exists(up)) {        # パレット名単位で置き換える
      u <- .fr_read(up)
      pal <- rbind(pal[!pal$palette %in% u$palette, names(u)], u)
    }
    ul <- file.path(user, "labels.csv")
    if (file.exists(ul)) {        # キー単位で置き換える
      u <- .fr_read(ul)
      lab <- rbind(lab[!lab$key %in% u$key, names(u)], u)
    }
  }
  .fr_cache$key <- key
  .fr_cache$tables <- list(pal = pal, lab = lab)
  .fr_cache$tables
}

# ------------------------------------------------------------------ サイズ（mm / pt）
FR_COL_MM  <- 84    # 2 段組みの 1 段分
FR_FULL_MM <- 172   # 本文の全幅
FR_BASE_PT <- 7

# ------------------------------------------------------------------ 言語
# Rscript recipe.R --lang=ja のように渡す（既定 both）。
fr_langs <- function(default = "both") {
  v <- .fr_arg("lang")
  if (is.null(v)) v <- default
  if (v == "both") c("en", "ja") else v
}

# 日本語フォントは OS ごとに選ぶ。options(figrecipes.font_ja = "...") で上書きできる。
fr_font <- function(lang, bold = FALSE) {
  if (lang != "ja") return(getOption("figrecipes.font_en", "Helvetica"))
  f <- getOption("figrecipes.font_ja", switch(
    Sys.info()[["sysname"]],
    Darwin  = "Hiragino Sans",
    Windows = "Yu Gothic",
    "Noto Sans CJK JP"))
  # Hiragino では fontface = "bold" でも W3 のままなので、W6 のファミリーを名前で指定する。
  if (bold && f == "Hiragino Sans") "Hiragino Sans W6" else f
}

# ------------------------------------------------------------------ パレットとラベル
# パレットの一覧（同梱＋自分の style/palettes.csv）。
fr_palettes <- function() .fr_tables()$pal

fr_palette <- function(name, n = NULL) {
  pal <- .fr_tables()$pal
  h <- pal$hex[pal$palette == name]
  if (!length(h)) stop("unknown palette: ", name)
  if (!is.null(n)) h <- h[seq_len(n)]
  h
}

fr_t <- function(key, lang) {
  lab <- .fr_tables()$lab
  vapply(key, function(k) {
    r <- lab[lab$key == k, ]
    if (!nrow(r)) return(k)
    v <- r[[lang]]
    gsub("\\\\n", "\n", if (is.na(v) || v == "") r$en else v)
  }, character(1), USE.NAMES = FALSE)
}

# 英語の水準名は長く、幅の狭い図では重なる。最初の空白で改行する。
fr_tick <- function(key, lang, wrap = FALSE) {
  s <- fr_t(key, lang)
  if (wrap && lang == "en") sub(" ", "\n", s, fixed = TRUE) else s
}

# alpha ではなく白と事前に混ぜておく。こうするとグリッド線や重なりが透けて見えない。
fr_opaque <- function(col, alpha) {
  m <- grDevices::col2rgb(col) / 255
  grDevices::rgb(t(1 - alpha + alpha * m))
}

fr_text_on <- function(fill) {
  m <- grDevices::col2rgb(fill) / 255
  ifelse(0.299 * m[1, ] + 0.587 * m[2, ] + 0.114 * m[3, ] < 0.55, "white", "black")
}

# ------------------------------------------------------------------ テーマ
theme_fr <- function(lang, base_pt = FR_BASE_PT) {
  theme_minimal(base_family = fr_font(lang), base_size = base_pt) +
    theme(
      text               = element_text(colour = "black"),
      axis.text          = element_text(colour = "black", size = base_pt - 0.5),
      axis.title.x       = element_text(margin = margin(t = 2.5)),   # こうしないと日本語の軸タイトルが詰まる
      axis.title.y       = element_text(margin = margin(r = 2.5)),
      panel.grid.minor   = element_blank(),
      panel.grid.major.x = element_blank(),
      panel.grid.major.y = element_line(colour = "grey85", linewidth = 0.25),
      axis.line          = element_line(colour = "black", linewidth = 0.3),
      axis.ticks         = element_line(colour = "black", linewidth = 0.3),
      axis.ticks.length  = unit(0.8, "mm"),
      legend.position    = "top",
      legend.justification = "left",
      legend.title       = element_text(size = base_pt - 0.5),
      legend.text        = element_text(size = base_pt - 0.5),
      legend.key.size    = unit(3, "mm"),
      legend.margin      = margin(0, 0, 0, 0),
      legend.box.spacing = unit(1, "mm"),
      strip.text         = element_text(size = base_pt, hjust = 0),
      plot.margin        = margin(2, 3, 2, 2)
    )
}

# ------------------------------------------------------------------ 統計の補助関数
# Cousineau-Morey の参加者内 CI（全参加者が全セルにそろっている前提）。
fr_within_ci <- function(d, id, cells, y, level = 0.95) {
  J <- nrow(dplyr::distinct(d[cells]))
  d |>
    dplyr::group_by(.data[[id]]) |>
    dplyr::mutate(.norm = .data[[y]] - mean(.data[[y]])) |>
    dplyr::ungroup() |>
    dplyr::mutate(.norm = .data$.norm + mean(.data[[y]])) |>
    dplyr::group_by(dplyr::across(dplyr::all_of(cells))) |>
    dplyr::summarise(mean = mean(.data[[y]]), n = dplyr::n(),
                     sd = sd(.data$.norm) * sqrt(J / (J - 1)), .groups = "drop") |>
    dplyr::mutate(half = qt(0.5 + level / 2, .data$n - 1) * .data$sd / sqrt(.data$n),
                  lo = .data$mean - .data$half, hi = .data$mean + .data$half)
}

# ------------------------------------------------------------------ 出力
# PDF も PNG も Cairo で書く。既定の pdf() デバイスは PostScript のフォント
# データベースで文字幅を測るが、そこに Hiragino は無い。するとラベルは代替フォントで
# 寸法が決まり（幅がずれ、文字が重なる）、R は Rplots.pdf も書き出す。
# 描画前に文字幅を測る処理（ggplotGrob、grobWidth、patchwork、cowplot の null デバイス）は
# すべて同じ Cairo デバイス上で動かすこと。
fr_save <- function(p, name, lang, w_mm, h_mm) {
  d <- file.path(fr_out_dir(), lang)
  dir.create(d, recursive = TRUE, showWarnings = FALSE)
  ggsave(file.path(d, paste0(name, ".pdf")), p, device = cairo_pdf,
         width = w_mm, height = h_mm, units = "mm")
  ggsave(file.path(d, paste0(name, ".png")), p, device = "png", type = "cairo",
         width = w_mm, height = h_mm, units = "mm", dpi = 200, bg = "white")
  invisible(file.path(d, paste0(name, c(".pdf", ".png"))))
}

# 出力先。--out= があればそれ、なければスクリプトの隣の out/。
fr_out_dir <- function() {
  o <- .fr_arg("out")
  if (is.null(o)) file.path(.fr_script_dir(), "out") else o
}

# ------------------------------------------------------------------ 入力
# レシピが読む CSV の場所。--data= があればそれ、なければスクリプトの隣の
# data/<name>、それもなければ同梱のサンプルデータ。
fr_data_path <- function(name) {
  d <- .fr_arg("data")
  if (!is.null(d)) return(d)
  local <- file.path(.fr_script_dir(), "data", name)
  if (file.exists(local)) local else .fr_ext("data", name)
}

fr_read_data <- function(name, ...) .fr_read_args(fr_data_path(name), ...)

.fr_read_args <- function(path, ...) read.csv(path, stringsAsFactors = FALSE,
                                              encoding = "UTF-8", fileEncoding = "UTF-8", ...)
