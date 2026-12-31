.PHONY: render-tex build search site previews check test clean

export PYTHONDONTWRITEBYTECODE := 1
export PYTHONPYCACHEPREFIX := /tmp/beonux-press-pycache

render-tex:
	@python3 scripts/build-docs.py --render-tex

build:
	@python3 scripts/build-docs.py --build --check

search:
	@python3 tools/build_search.py

site: search
	@cat styles/*.css > _layouts/styles.css
	@ssg build -f ssg.toml
	@mkdir -p public/images public/assets
	@cp -a images/. public/images/
	@cp -a assets/docs-search.js assets/search-en.json assets/search-fr.json public/assets/
	@cp -a assets/marks public/assets/
	@cp -a assets/_root/. public/
	@cp CNAME public/CNAME
	@python3 scripts/package-media-kit.py
	@python3 tools/finish_site.py public
	@python3 tools/name_tables.py public
	@python3 tools/french_spaces.py public
	@python3 tools/prepare_publishing.py public

previews:
	@python3 scripts/build-docs.py --previews /tmp/beonux-press-previews

check:
	@python3 scripts/check-diagrams.py
	@python3 scripts/check_pictures.py
	@python3 scripts/check-readme.py
	@python3 scripts/check-name.py
	@python3 scripts/check_names.py
	@python3 -I scripts/check_links.py --except content --except assets/_root
	@python3 -I scripts/check_form.py --except content --except assets --except faq
	@python3 -I scripts/check_snippets.py
	@python3 -I scripts/check_spelling.py
	@python3 -I scripts/check_complexity.py
	@python3 -I scripts/check_js.py
	@python3 -I scripts/check_versions.py
	@python3 -I scripts/check_dependencies.py
	@python3 scripts/build-docs.py --check
	@python3 tools/build_search.py --check
	@python3 -c 'import tomllib; tomllib.load(open("ssg.toml", "rb"))'
	@test "$$(cat CNAME)" = "media.beonux.com"
	@test -f tex/beonux-press.cls
	@echo "[check] beonux-press checks passed."

# The tests read the built pages, so the build comes first.
test: check
	@if command -v ssg >/dev/null 2>&1; then $(MAKE) site >/dev/null; fi
	@python3 -m unittest discover -s tests -v
	@if command -v ssg >/dev/null 2>&1; then \
		test -f public/index.html && \
		python3 -I scripts/check_page_links.py public && \
		test -f public/fr/index.html && \
		test -f public/downloads/beonux-press-kit-0.0.1.zip && \
		test -f public/downloads/SHA256SUMS && \
		python3 scripts/check-readability-and-layout.py --public public --kept docs/QUALITY-BASELINE.md && \
		python3 scripts/check_touch.py public && \
		python3 scripts/check_fit.py public && \
		echo "[test] ssg media.beonux.com build, ZIP bundles, and EN/FR readability + browser gate verified."; \
	fi
	@echo "[test] beonux-press tests passed."

# Not part of check: the pictures go online with the release.
.PHONY: live-pictures
live-pictures: site
	@python3 tools/live_pictures.py public

# Write the report on every page again, after a change of its words.
.PHONY: quality
quality: site
	@python3 scripts/check-readability-and-layout.py --public public --baseline docs/QUALITY-BASELINE.md

clean:
	@rm -rf public

.PHONY: bench
bench:
	@python3 scripts/bench.py

.PHONY: coverage
coverage: site
	@python3 scripts/coverage.py
	@python3 scripts/browser_coverage.py

.PHONY: telemetry
telemetry:
	@python3 scripts/observability.py

.PHONY: sbom
sbom:
	@python3 scripts/sbom.py --verify

# Every file of a release, made twice and compared. It sends nothing.
.PHONY: release
release:
	@python3 scripts/release.py try

.PHONY: licences
licences:
	@reuse lint --quiet
