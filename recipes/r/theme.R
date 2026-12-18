# Shared style for the ggplot2 recipes.
#
# Every recipe starts with
#
#   here <- ...; source(file.path(here, "theme.R"))
#   for (lang in fr_langs()) { ...; fr_save(p, "name", lang, w_mm, h_mm) }
#
# Only ggplot2, dplyr, tidyr and colorspace (optional) are needed; palettes and
# labels are read from style/*.csv with base R, so no JSON/YAML package.

suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(tidyr)
})

FR_ROOT <- normalizePath(file.path(here, "..", ".."))
FR_DATA <- file.path(FR_ROOT, "data")

# ------------------------------------------------------------------ sizes (mm / pt)
FR_COL_MM  <- 84    # one column of a two-column layout
FR_FULL_MM <- 172   # full text width
FR_BASE_PT <- 7

# ------------------------------------------------------------------ language
fr_langs <- function() {
  a <- commandArgs(trailingOnly = TRUE)
  v <- sub("^--lang=", "", a[grepl("^--lang=", a)])
  if (!length(v)) v <- "both"
  if (v == "both") c("en", "ja") else v
}

# Japanese font by platform; override with options(figrecipes.font_ja = "...").
fr_font <- function(lang, bold = FALSE) {
  if (lang != "ja") return(getOption("figrecipes.font_en", "Helvetica"))
  f <- getOption("figrecipes.font_ja", switch(
    Sys.info()[["sysname"]],
    Darwin  = "Hiragino Sans",
    Windows = "Yu Gothic",
    "Noto Sans CJK JP"))
  # fontface = "bold" stays at W3 for Hiragino: ask for the W6 family by name.
  if (bold && f == "Hiragino Sans") "Hiragino Sans W6" else f
}

# ------------------------------------------------------------------ palettes and labels
.fr_pal <- read.csv(file.path(FR_ROOT, "style", "palettes.csv"),
                    stringsAsFactors = FALSE, encoding = "UTF-8")
.fr_lab <- read.csv(file.path(FR_ROOT, "style", "labels.csv"),
                    stringsAsFactors = FALSE, encoding = "UTF-8")

fr_palette <- function(name, n = NULL) {
  h <- .fr_pal$hex[.fr_pal$palette == name]
  if (!length(h)) stop("unknown palette: ", name)
  if (!is.null(n)) h <- h[seq_len(n)]
  h
}

fr_t <- function(key, lang) {
  vapply(key, function(k) {
    r <- .fr_lab[.fr_lab$key == k, ]
    if (!nrow(r)) return(k)
    v <- r[[lang]]
    gsub("\\\\n", "\n", if (is.na(v) || v == "") r$en else v)
  }, character(1), USE.NAMES = FALSE)
}

# English level names are long and collide in narrow figures: break at the first space.
fr_tick <- function(key, lang, wrap = FALSE) {
  s <- fr_t(key, lang)
  if (wrap && lang == "en") sub(" ", "\n", s, fixed = TRUE) else s
}

# Pre-blend with white instead of alpha, so grid lines and overlaps do not show through.
fr_opaque <- function(col, alpha) {
  m <- grDevices::col2rgb(col) / 255
  grDevices::rgb(t(1 - alpha + alpha * m))
}

fr_text_on <- function(fill) {
  m <- grDevices::col2rgb(fill) / 255
  ifelse(0.299 * m[1, ] + 0.587 * m[2, ] + 0.114 * m[3, ] < 0.55, "white", "black")
}

# ------------------------------------------------------------------ theme
theme_fr <- function(lang, base_pt = FR_BASE_PT) {
  theme_minimal(base_family = fr_font(lang), base_size = base_pt) +
    theme(
      text               = element_text(colour = "black"),
      axis.text          = element_text(colour = "black", size = base_pt - 0.5),
      axis.title.x       = element_text(margin = margin(t = 2.5)),   # Japanese titles sit tight otherwise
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

# ------------------------------------------------------------------ statistics helpers
# Cousineau-Morey within-participant CI (every participant in every cell).
fr_within_ci <- function(d, id, cells, y, level = 0.95) {
  J <- nrow(distinct(d[cells]))
  d |>
    group_by(.data[[id]]) |>
    mutate(.norm = .data[[y]] - mean(.data[[y]])) |>
    ungroup() |>
    mutate(.norm = .norm + mean(.data[[y]])) |>
    group_by(across(all_of(cells))) |>
    summarise(mean = mean(.data[[y]]), n = n(),
              sd = sd(.norm) * sqrt(J / (J - 1)), .groups = "drop") |>
    mutate(half = qt(0.5 + level / 2, n - 1) * sd / sqrt(n),
           lo = mean - half, hi = mean + half)
}

# ------------------------------------------------------------------ output
# Use Cairo for both PDF and PNG. The default pdf() device measures text with
# the PostScript font database, which has no Hiragino: labels are then sized
# with a fallback font (wrong widths, overlapping text) and R writes Rplots.pdf.
# Anything that measures text before drawing (ggplotGrob, grobWidth, patchwork,
# cowplot's null device) must run on the same Cairo device.
fr_save <- function(p, name, lang, w_mm, h_mm) {
  pdf_dir <- file.path(FR_ROOT, "out", lang, "r")
  png_dir <- file.path(FR_ROOT, "gallery", lang, "r")
  dir.create(pdf_dir, recursive = TRUE, showWarnings = FALSE)
  dir.create(png_dir, recursive = TRUE, showWarnings = FALSE)
  ggsave(file.path(pdf_dir, paste0(name, ".pdf")), p, device = cairo_pdf,
         width = w_mm, height = h_mm, units = "mm")
  ggsave(file.path(png_dir, paste0(name, ".png")), p, device = "png", type = "cairo",
         width = w_mm, height = h_mm, units = "mm", dpi = 200, bg = "white")
  invisible(NULL)
}
