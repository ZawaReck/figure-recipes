# パレットの色覚多様性チェック（Python 版 figrecipes check-colors と同じ計算）。
#
# 1. P 型・D 型・T 型の見え方を模擬する（Machado, Oliveira & Fernandes 2009、
#    強度 1.0、線形 RGB で適用。colorspace::protan() などと同じ結果）。
# 2. すべての色の組の CIEDE2000 色差を、通常と各模擬の見え方で測る。
# 3. 最小の色差が 6 未満なら FAIL、12 未満なら warn。
#
# しきい値は実用上の目安で、規格ではない。Adobe Color のアクセシビリティツール
# （https://color.adobe.com/create/color-accessibility）でも照合すること。

.fr_cvd <- list(
  protan = matrix(c(0.152286, 1.052583, -0.204868,
                    0.114503, 0.786281, 0.099216,
                    -0.003882, -0.048116, 1.051998), 3, byrow = TRUE),
  deutan = matrix(c(0.367322, 0.860646, -0.227968,
                    0.280085, 0.672501, 0.047413,
                    -0.011820, 0.042940, 0.968881), 3, byrow = TRUE),
  tritan = matrix(c(1.255528, -0.076749, -0.178779,
                    -0.078411, 0.930809, 0.147602,
                    0.004733, 0.691367, 0.303900), 3, byrow = TRUE)
)

.fr_lin <- function(c) ifelse(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055)^2.4)
.fr_unlin <- function(c) {
  c <- pmin(pmax(c, 0), 1)
  ifelse(c <= 0.0031308, 12.92 * c, 1.055 * c^(1 / 2.4) - 0.055)
}

.fr_simulate <- function(rgb, kind) {
  if (kind == "normal") return(rgb)
  .fr_unlin(as.vector(.fr_cvd[[kind]] %*% .fr_lin(rgb)))
}

.fr_lab <- function(rgb) {
  m <- matrix(c(0.4124564, 0.3575761, 0.1804375,
                0.2126729, 0.7151522, 0.0721750,
                0.0193339, 0.1191920, 0.9503041), 3, byrow = TRUE)
  xyz <- as.vector(m %*% .fr_lin(rgb)) / c(0.95047, 1, 1.08883)
  eps <- 216 / 24389
  k <- 24389 / 27
  f <- ifelse(xyz > eps, xyz^(1 / 3), (k * xyz + 16) / 116)
  c(116 * f[2] - 16, 500 * (f[1] - f[2]), 200 * (f[2] - f[3]))
}

# CIEDE2000（Sharma, Wu & Dalal 2005）、kL = kC = kH = 1。
.fr_de2000 <- function(l1, l2) {
  rad <- pi / 180
  C1 <- sqrt(l1[2]^2 + l1[3]^2); C2 <- sqrt(l2[2]^2 + l2[3]^2)
  Cb <- (C1 + C2) / 2
  G <- 0.5 * (1 - sqrt(Cb^7 / (Cb^7 + 25^7)))
  a1 <- (1 + G) * l1[2]; a2 <- (1 + G) * l2[2]
  C1p <- sqrt(a1^2 + l1[3]^2); C2p <- sqrt(a2^2 + l2[3]^2)
  h1 <- (atan2(l1[3], a1) / rad) %% 360; h2 <- (atan2(l2[3], a2) / rad) %% 360
  dL <- l2[1] - l1[1]; dC <- C2p - C1p
  dh <- if (C1p * C2p == 0) 0 else if (abs(h2 - h1) <= 180) h2 - h1 else if (h2 - h1 > 180) h2 - h1 - 360 else h2 - h1 + 360
  dH <- 2 * sqrt(C1p * C2p) * sin(dh / 2 * rad)
  Lb <- (l1[1] + l2[1]) / 2; Cbp <- (C1p + C2p) / 2
  hb <- if (C1p * C2p == 0) h1 + h2 else if (abs(h1 - h2) <= 180) (h1 + h2) / 2 else if (h1 + h2 < 360) (h1 + h2 + 360) / 2 else (h1 + h2 - 360) / 2
  Tt <- 1 - 0.17 * cos((hb - 30) * rad) + 0.24 * cos(2 * hb * rad) +
    0.32 * cos((3 * hb + 6) * rad) - 0.20 * cos((4 * hb - 63) * rad)
  dth <- 30 * exp(-((hb - 275) / 25)^2)
  Rc <- 2 * sqrt(Cbp^7 / (Cbp^7 + 25^7))
  Sl <- 1 + 0.015 * (Lb - 50)^2 / sqrt(20 + (Lb - 50)^2)
  Sc <- 1 + 0.045 * Cbp
  Sh <- 1 + 0.015 * Cbp * Tt
  Rt <- -sin(2 * dth * rad) * Rc
  sqrt((dL / Sl)^2 + (dC / Sc)^2 + (dH / Sh)^2 + Rt * (dC / Sc) * (dH / Sh))
}

# パレット名（fr_palettes() にあるもの）か、hex の文字ベクトルを検査する。
#   fr_check_colors("cat4")
#   fr_check_colors(c("#E69F00", "#56B4E9", "#009E73"))
# 組ごとの色差の data.frame を invisible で返す。FAIL があれば attr(, "fail") が TRUE。
fr_check_colors <- function(colors, fail = 6, warn = 12, lang = NULL) {
  name <- "custom"
  if (length(colors) == 1 && !startsWith(colors, "#")) {
    name <- colors
    colors <- fr_palette(colors)
  }
  rgb <- lapply(colors, function(h) as.vector(col2rgb(h)) / 255)
  pairs <- utils::combn(seq_along(colors), 2)
  rows <- list()
  for (kind in c("normal", "protan", "deutan", "tritan")) {
    lab <- lapply(rgb, function(c) .fr_lab(.fr_simulate(c, kind)))
    for (k in seq_len(ncol(pairs))) {
      i <- pairs[1, k]; j <- pairs[2, k]
      rows[[length(rows) + 1]] <- data.frame(vision = kind, i = i, j = j,
                                             col_i = colors[i], col_j = colors[j],
                                             de2000 = .fr_de2000(lab[[i]], lab[[j]]))
    }
  }
  r <- do.call(rbind, rows)
  r$status <- ifelse(r$de2000 < fail, "FAIL", ifelse(r$de2000 < warn, "warn", "ok"))
  verdict <- if (any(r$status == "FAIL")) "FAIL" else if (any(r$status == "warn")) "warn" else "PASS"
  ja <- .fr_lang(lang) == "ja"
  cat(sprintf("== %s (%d %s) -> %s\n", name, length(colors), if (ja) "色" else "colours", verdict))
  cat(if (ja) "   見え方ごとの最小 ΔE2000:\n" else "   min ΔE2000 per vision type:\n")
  for (kind in c("normal", "protan", "deutan", "tritan")) {
    s <- r[r$vision == kind, ]
    w <- s[which.min(s$de2000), ]
    cat(sprintf("     %-7s %6.1f  %s vs %s  %s\n", kind, w$de2000, w$col_i, w$col_j, w$status))
  }
  bad <- r[r$status != "ok", ]
  if (nrow(bad)) {
    cat(if (ja) "   しきい値を下回る組:\n" else "   pairs below threshold:\n")
    bad <- bad[order(bad$de2000), ]
    for (k in seq_len(nrow(bad)))
      cat(sprintf("     %-4s %-7s %s vs %s  ΔE=%.1f\n", bad$status[k], bad$vision[k],
                  bad$col_i[k], bad$col_j[k], bad$de2000[k]))
  }
  cat(if (ja) "https://color.adobe.com/create/color-accessibility でも手作業で照合すること\n"
      else "Cross-check by hand at https://color.adobe.com/create/color-accessibility\n")
  attr(r, "fail") <- verdict == "FAIL"
  invisible(r)
}
