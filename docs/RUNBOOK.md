# Operations Runbook: Beonux Press Kit & Newsroom (`beonux-press`)

## Purpose

This runbook defines deterministic verification, release readiness,
observability, and rollback procedures for `beonux/beonux-press`.

## Local Verification Checklist

Run every verification gate from the repository root:

```bash
make lean
make test
make coverage
make bench
make sbom
make telemetry
```

## Telemetry and SBOM Contracts

### Telemetry (`beonux.telemetry.v1`)

`python3 scripts/observability.py` emits a deterministic JSON document
recording:

- `lean_theorems` and `lean_sorry_free`: count and soundness of Lean 4 proofs.
- `security_proofs`: confirmation that `Security.lean` is present and verified.
- `fuzz_targets`: number of ClusterFuzzLite targets under `fuzz/`.
- `workflows` and `workflows_sha_pinned`: strict 40-character SHA pinning audit.
- `reuse_present` and `licenses_dir`: REUSE 3.3 compliance status.
- `sbom_generator`, `architecture_doc`, `threat_model_doc`, `runbook_doc`:
  supply-chain and governance readiness flags.

### Deterministic SBOM (`SPDX-2.3`)

`python3 scripts/sbom.py` generates a byte-deterministic SPDX 2.3 JSON
bill of materials with SHA-256 digests for every tracked source file and
verifies double-run byte identity via `--verify`.

## Publishing

`.github/workflows/pages.yml` builds the press room, keeps the tested package and publishes that package. A pull request goes to a preview address that search engines are told to leave out. `main` goes to `media.beonux.com`.

- `tools/prepare_publishing.py` runs last in `make build`. It removes empty generated files and writes the 404 page of each language, `_headers`, `.assetsignore` and `security.txt`.
- The job needs the environments `preview` and `production`, each with the secret `CLOUDFLARE_API_TOKEN` and the variable `CLOUDFLARE_ACCOUNT_ID`. Without a key, the preview step says so and stops without an error.
- To try the result without publishing: `npm ci --prefix tools --ignore-scripts`, then `tools/node_modules/.bin/wrangler deploy --dry-run --env production`.
- To undo a release: Cloudflare, Workers, `beonux-press`, Deployments, then roll back to the version before.

## Incident Response and Rollback

1. **Failed CI or Regression:** Halt merge on `feat/v0.0.1`, inspect failing
   gate logs, reproduce locally with `make test` / `make lean` / `make coverage`,
   and fix root cause before re-pushing signed commits.
2. **Supply-Chain Alert:** Rotate credentials if needed, audit workflow SHAs
   via `python3 scripts/observability.py`, regenerate and compare SPDX SBOM
   digests via `python3 scripts/sbom.py --verify`.
3. **Runtime / Boot Regression (OS Components):** Rely on automatic A/B
   rollback to the last known-good verified slot and inspect health telemetry.
