# Beonux Press Agent Instructions

Until the launch merge to `origin/main`, keep all release work on `feat/v0.0.1`. The launch waits for the signed Beonux image and has no date. Do not increment the release version or merge the launch PR before the owner says so.

This repository follows `sebastienrousseau/standards`.
- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; never commit directly to `main`.
- **Verification:** Always run `make check` after changes.
