# 1. Publish the press room on Cloudflare

Status: accepted
Date: 2026-12-29

## Context

Every website of the project runs on Cloudflare Workers static assets. The press room had no way to be published. Publishing needs Cloudflare's own tool, wrangler, which this repository did not have.

## Decision

Use wrangler 4.173.1, approved by the owner on 2026-12-29. `tools/package-lock.json` fixes it and the packages it brings: 139 in all, from Cloudflare and its suppliers on the npm registry. `npm audit` reported no known fault that day. Writing our own upload tool would mean keeping up with a private interface that Cloudflare may change.

## Consequences

wrangler runs only in the publishing job and never reaches a reader. Dependabot watches the lock file. Security headers are set in `assets/worker-headers`.
