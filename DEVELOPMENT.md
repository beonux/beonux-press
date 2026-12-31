# Development (beonux-press)

Run `make check` locally to reproduce the CI gate.

See `AGENTS.md` for repository rules and versioning (`0.0.1` increments).

## In a container

An editor that knows dev containers opens this repository with everything that `make site check release` needs. The image is Ubuntu 26.04, held by its checksum, and CI builds and uses it. The tests that look at the pages in a browser are not part of it, because Ubuntu has no Chromium package outside of Snap. CI runs them.
