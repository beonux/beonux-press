# Beonux v0.0.1 — Midnight January 1st Launch Plan & Outreach Kit

## Part 1: New Year's Eve Release Countdown (Target: Jan 1, 2027 · 00:00 UTC)

### T-10 Days (Dec 21–23): Freeze & Green CI
- [ ] Verify all 16 `beonux` PRs (`beonux-core`, `beonux-iso`, `beonux-calamares`, `beonux-settings`, `beonux-ai`, `beonux-plymouth`, `beonux-upgrade`, `beonux-recovery`, `beonux-decisions`, `beonux-shell`, `beonux-icons`, `beonux-fonts`, `beonux-wiki`, `beonux-press`, `beonux.github.io`, `.github`) are 100% green and merged to `main`.
- [ ] Build signed `x86-64-v3` and `znver4` OS images + Live ISOs (`SHA256SUMS` + GPG signatures).
- [ ] Test Live USB boot + install on bare metal (AMD `znver4` desktop + Apple MacBook Air 2019).

### T-7 Days (Dec 24–27): Cloudflare, Email & Embargoed Press
- [ ] Deploy `beonux.github.io` (`beonux.com`) and `beonux-wiki` (`wiki.beonux.com`) to Cloudflare Pages.
- [ ] Configure Cloudflare Email Routing (`contact@beonux.com`, `security@beonux.com`, `press@beonux.com`, `hello@beonux.com`, `support@beonux.com` → Gmail) + Gmail "Send mail as" SMTP.
- [ ] Verify Google Search Console, Bing Webmaster Tools, and `sitemap.xml` indexing.
- [ ] Send embargoed Reviewer's Guide + ISO link to early Linux YouTubers and press (`Embargo: Jan 1, 00:00 UTC`).

### T-1 Day (Dec 31): Final Pre-Flight
- [ ] Tag `v0.0.1` across `beonux-core`, `beonux-iso`, `beonux-settings`, `beonux-upgrade`.
- [ ] Upload final ISO artifacts + `SHA256SUMS` to GitHub Releases (`beonux/beonux-iso`).
- [ ] Pre-stage release announcement posts and DistroWatch email (`distro@distrowatch.com`).

### T-0 (Jan 1, 00:00 UTC): Launch!
- [ ] Publish GitHub Releases (`v0.0.1`) and lift embargo.
- [ ] Send DistroWatch (`distro@distrowatch.com`) + DistroWiz submissions with direct ISO URL and `SHA256SUMS`.
- [ ] Publish launch announcement to Hacker News (`Show HN`), Reddit (`r/Linux`, `r/DistroHopping`), Mastodon/Fosstodon (`#Linux`), and Lobsters.
- [ ] Send press release to 9to5Linux, It's FOSS, Linuxiac, Phoronix, LWN.net, LXer, Linux Today, and Linux podcasts.

---

## Part 2: Targeted Distro Outreach Directory

1. **Distro Directories & Trackers:** DistroWatch (`distro@distrowatch.com`), DistroWiz, Arch Linux Forums (derivative rules).
2. **Linux & Open-Source Press:** 9to5Linux, It's FOSS, Linuxiac, Phoronix (CPU-tier & BORE benchmarks), LWN.net (dm-verity + PQC + A/B architecture), LXer, Linux Today.
3. **Linux YouTubers:** DistroTube, The Linux Experiment, Linux Tex, 9to5Linux, Gary Newell, Michael Horn, TechHut.
4. **Podcasts & Communities:** LINUX Unplugged, Late Night Linux, Destination Linux, This Week in Linux, The Linux Cast, `r/Linux`, `r/DistroHopping`, Hacker News (`Show HN`), Fosstodon (`#Linux`), Lobsters.
