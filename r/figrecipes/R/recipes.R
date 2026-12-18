# レシピの一覧・コピーと、上書き用 style/ の作成。
# メッセージの言語は lang 引数で選ぶ。既定は options(figrecipes.lang =) か "ja"。

.fr_lang <- function(lang) if (is.null(lang)) getOption("figrecipes.lang", "ja") else lang
.fr_m <- function(lang, ja, en) if (.fr_lang(lang) == "ja") ja else en

.fr_recipe_files <- function() {
  d <- system.file("recipes", package = "figrecipes")
  sort(list.files(d, pattern = "^[0-9]{2}_.*\\.R$", full.names = TRUE))
}

.fr_find_recipe <- function(name) {
  f <- .fr_recipe_files()
  stem <- sub("\\.R$", "", basename(f))
  hit <- f[stem == name | sub("_.*$", "", stem) == name | startsWith(stem, name)]
  if (length(hit)) hit[[1]] else NULL
}

# レシピの一覧を表示し、data.frame で返す。
fr_list_recipes <- function(lang = NULL) {
  f <- .fr_recipe_files()
  out <- data.frame(number = sub("_.*$", "", basename(f)),
                    recipe = sub("\\.R$", "", basename(f)), stringsAsFactors = FALSE)
  print(out, row.names = FALSE)
  message(.fr_m(lang, "コピー: fr_add_recipe(\"01\")", "Copy one: fr_add_recipe(\"01\")"))
  invisible(out)
}

# レシピとサンプルデータを手元にコピーする。
#   fr_add_recipe("01")                    # figures/01_box_within.R と figures/data/ を作る
#   fr_add_recipe(c("05", "10"), to = "R/figures")
# claude = TRUE なら、作図ルールを <to>/CLAUDE.md としてコピーする（Claude Code が読む）。
# 利用者が書き換えるので、すでにあれば上書きしない。
fr_add_recipe <- function(recipes, to = "figures", data = TRUE, overwrite = FALSE,
                          claude = TRUE, lang = NULL) {
  dir.create(to, recursive = TRUE, showWarnings = FALSE)
  copied <- character()
  for (name in recipes) {
    src <- .fr_find_recipe(name)
    if (is.null(src)) {
      warning(.fr_m(lang, paste0("レシピ ", name, " が見つからない（fr_list_recipes() で一覧）"),
                    paste0("no recipe ", name, " (see fr_list_recipes())")), call. = FALSE)
      next
    }
    target <- file.path(to, basename(src))
    if (file.exists(target) && !overwrite) {
      message(.fr_m(lang, "スキップ（すでにある。上書きは overwrite = TRUE）: ",
                    "skip (exists; overwrite = TRUE to replace): "), target)
    } else {
      file.copy(src, target, overwrite = TRUE)
      copied <- c(copied, target)
      message(.fr_m(lang, "コピー: ", "copied: "), target)
    }
    if (data) {
      txt <- readLines(src, encoding = "UTF-8", warn = FALSE)
      csv <- unique(regmatches(txt, regexpr("(?<=fr_read_data\\(\")[^\"]+\\.csv", txt, perl = TRUE)))
      for (f in csv) {
        dd <- file.path(to, "data", f)
        if (file.exists(dd)) next
        dir.create(dirname(dd), recursive = TRUE, showWarnings = FALSE)
        file.copy(.fr_ext("data", f), dd)
        message(.fr_m(lang, "サンプルデータ: ", "sample data: "), dd)
      }
    }
  }
  cm <- file.path(to, "CLAUDE.md")
  if (length(copied) && claude && !file.exists(cm)) {
    file.copy(.fr_ext("templates", "CLAUDE.md"), cm)
    message(.fr_m(lang, "作図ルール（Claude Code 用）: ", "figure rules (for Claude Code): "), cm)
  }
  if (length(copied)) {
    f <- copied[[1]]
    message(.fr_m(lang,
      paste0("\n次に（プロジェクトの直下で）:\n",
             "  Rscript ", f, " --lang=ja                 # サンプルデータで描く -> ", to, "/out/ja/\n",
             "  Rscript ", f, " --lang=ja --data=my.csv   # 自分のデータで描く\n",
             "列名・ORDER・ラベルのキーを自分のデータに合わせて書き換える。\n",
             "色やラベルを変えるなら: fr_init_style(\"", to, "\")"),
      paste0("\nNext (from the project root):\n",
             "  Rscript ", f, " --lang=en                 # sample data -> ", to, "/out/en/\n",
             "  Rscript ", f, " --lang=en --data=my.csv   # your own data\n",
             "Edit the column names, ORDER and label keys to match your data.\n",
             "To change colours or labels: fr_init_style(\"", to, "\")")))
  }
  invisible(copied)
}

# 色・ラベルを上書きする <to>/style/palettes.csv と labels.csv を作る。
# ここに書いたパレット名・ラベルのキーだけが、同梱の定義を上書きする。
fr_init_style <- function(to = "figures", overwrite = FALSE, lang = NULL) {
  d <- file.path(to, "style")
  dir.create(d, recursive = TRUE, showWarnings = FALSE)
  for (f in c("palettes.csv", "labels.csv")) {
    target <- file.path(d, f)
    if (file.exists(target) && !overwrite) {
      message(.fr_m(lang, "スキップ（すでにある）: ", "skip (exists): "), target)
      next
    }
    file.copy(.fr_ext("style", f), target, overwrite = TRUE)
    message(.fr_m(lang, "作成: ", "created: "), target)
  }
  message(.fr_m(lang,
    "ここに書いたパレット名・ラベルのキーだけが同梱の定義を上書きする。不要な行は消してよい。\n色を変えたら: fr_check_colors(\"<パレット名>\")",
    "Rows you keep here override the bundled palettes / labels; delete the rest.\nAfter changing colours: fr_check_colors(\"<palette>\")"))
  invisible(d)
}
