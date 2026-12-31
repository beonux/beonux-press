# Development (beonux-press)

Run `make test coverage bench` before pushing. CI runs the same, and `ruff check .` with `ruff format --check .`. `make check` is the first part of `make test`, for a quick look.

See `AGENTS.md` for repository rules and versioning (`0.0.1` increments).

## What the checks cover

The checks run on Ubuntu alone. The website is a folder of files that is the same wherever it is made. CI looks at its pages in Chrome, and not in Firefox or Safari. The PDF files need TeX Live, so they are made on a developer's computer and are part of the repository.

`scripts/check_complexity.py` measures the Python code. The JavaScript is not measured for complexity, because Node.js brings no program that reads its own language.

## In a container

An editor that knows dev containers opens this repository with everything that `make site check release` needs. The image is Ubuntu 26.04, held by its checksum, and CI builds and uses it. The tests that look at the pages in a browser are not part of it, because Ubuntu has no Chromium package outside of Snap. CI runs them.
