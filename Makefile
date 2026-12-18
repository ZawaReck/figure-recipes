PY ?= .venv/bin/python
LANG_ARG ?= both

.PHONY: all data figures python r colors gallery clean

all: data figures colors gallery

data:
	$(PY) tools/make_dummy_data.py

figures: python r

python:
	cd recipes/python && for f in [0-9]*.py; do echo "$$f"; ../../$(PY) $$f --lang $(LANG_ARG) || exit 1; done

r:
	cd recipes/r && for f in [0-9]*.R; do echo "$$f"; Rscript $$f --lang=$(LANG_ARG) || exit 1; done

colors:
	$(PY) tools/colorcheck.py --preview docs/img/palettes_cvd.png || true

gallery:
	$(PY) tools/update_readme_gallery.py

clean:
	rm -rf out
