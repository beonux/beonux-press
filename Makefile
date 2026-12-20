.PHONY: render-tex build previews check test

export PYTHONDONTWRITEBYTECODE := 1
export PYTHONPYCACHEPREFIX := /tmp/beonux-press-pycache

render-tex:
	@python3 scripts/build-docs.py --render-tex

build:
	@python3 scripts/build-docs.py --build --check

previews:
	@python3 scripts/build-docs.py --previews /tmp/beonux-press-previews

check:
	@python3 scripts/check-readme.py
	@python3 scripts/build-docs.py --check
	@test -f tex/beonux-press.cls
	@test -f assets/beonux-demo.gif
	@echo "[check] beonux-press checks passed."

test: check
	@python3 -m unittest discover -s tests -v
	@echo "[test] beonux-press tests passed."
