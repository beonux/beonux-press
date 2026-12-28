# Launch schedule

> Follow our launch phases, embargo lift, and press news steps. The date follows the signed image.

## Download the launch plan

- [Launch & Outreach Plan PDF](/downloads/files/distro-launch-and-release-plan.pdf) (Dusk cover, 3 pages)
- [LaTeX source (.tex)](/downloads/files/distro-launch-and-release-plan.tex) · [Markdown (.md)](/downloads/files/distro-launch-and-release-plan.md)

## Release phases

| Phase | Starts when | Key deliverables |
| --- | --- | --- |
| Freeze | The image is final | Green CI across all 16 repos, signed `x86-64-v3` and `znver4` ISOs, bare-metal Mac & Zen 4 tests |
| Sites and press | Every check is green | Deploy `beonux.com`, `wiki.beonux.com`, and `media.beonux.com`; send embargoed review kits |
| Final check | Press kits are out | Tag `v0.0.1`, upload final ISO + `SHA256SUMS`, stage directory notices |
| Launch | The signed image is ready to publish | Lift embargo, publish GitHub Releases, notify press and distro trackers |

## Distribution channels

We send the launch note to DistroWatch and DistroWiz first. Next, we brief Linux news sites like 9to5Linux, It's FOSS, Linuxiac, Phoronix, and LWN. We also share early ISOs with video reviewers, podcasts, Hacker News, Lobsters, and Mastodon.
