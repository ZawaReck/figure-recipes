# 使い方: make setup（初回）→ make all
SHELL := /bin/bash
PY ?= .venv/bin/python
LANG_ARG ?= both
RLIB := .rlib
RPKG := r/figrecipes

.PHONY: all setup data figures python r r-install sync-r check-sync colors gallery build clean

all: data sync-r figures colors gallery

setup:
	python3 -m venv .venv && .venv/bin/pip install -e ".[stats]" build

data:
	$(PY) tools/make_dummy_data.py

figures: python r

# レシピは out/<engine>/<lang>/ に書き、PNG だけを gallery/<lang>/<engine>/ に集める
python:
	cd recipes/python && for f in [0-9]*.py; do echo "$$f"; ../../$(PY) $$f --lang $(LANG_ARG) --out ../../out/python || exit 1; done
	for l in en ja; do [ -d out/python/$$l ] && mkdir -p gallery/$$l/python && cp out/python/$$l/*.png gallery/$$l/python/; done; true

# R パッケージは自分のディレクトリの外を参照できないので、正本（style/、data/、recipes/r/）を写す
sync-r:
	mkdir -p $(RPKG)/inst/extdata/style $(RPKG)/inst/extdata/data $(RPKG)/inst/extdata/templates $(RPKG)/inst/recipes
	cp style/palettes.csv style/labels.csv $(RPKG)/inst/extdata/style/
	cp templates/CLAUDE.md $(RPKG)/inst/extdata/templates/
	rm -f $(RPKG)/inst/extdata/data/*.csv && cp data/*.csv $(RPKG)/inst/extdata/data/
	rm -f $(RPKG)/inst/recipes/*.R && cp recipes/r/[0-9]*.R $(RPKG)/inst/recipes/

# 写しが正本とずれていないか（コミット前に実行する）
check-sync:
	@diff -r -q style $(RPKG)/inst/extdata/style
	@diff -r -q templates $(RPKG)/inst/extdata/templates
	@diff -q <(ls data/*.csv | xargs -n1 basename) <(ls $(RPKG)/inst/extdata/data/*.csv | xargs -n1 basename)
	@for f in data/*.csv; do cmp -s $$f $(RPKG)/inst/extdata/data/$$(basename $$f) || { echo "differs: $$f"; exit 1; }; done
	@for f in recipes/r/[0-9]*.R; do cmp -s $$f $(RPKG)/inst/recipes/$$(basename $$f) || { echo "differs: $$f"; exit 1; }; done
	@echo "sync OK"

r-install: sync-r
	mkdir -p $(RLIB) && R CMD INSTALL --no-docs -l $(RLIB) $(RPKG) >/dev/null

r: r-install
	cd recipes/r && for f in [0-9]*.R; do echo "$$f"; R_LIBS=../../$(RLIB) Rscript $$f --lang=$(LANG_ARG) --out=../../out/r >/dev/null || exit 1; done
	for l in en ja; do [ -d out/r/$$l ] && mkdir -p gallery/$$l/r && cp out/r/$$l/*.png gallery/$$l/r/; done; true

# 悪い例のパレットを含むので FAIL が出るのは正常
colors:
	.venv/bin/figrecipes check-colors --preview docs/img/palettes_cvd.png || true

gallery:
	$(PY) tools/update_readme_gallery.py

build:
	$(PY) -m build --outdir dist .

clean:
	rm -rf out dist $(RLIB)
