<!-- SPDX-License-Identifier: MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-press</h1>

<p align="center">
  Tell the Beonux story with a desktop tour, a fact sheet and a hands-on review guide.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-press/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-press/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-press/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="DEVELOPMENT.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-press"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-press?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=for-the-badge" alt="License: MIT" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Make-93450a.svg?style=for-the-badge&amp;logo=linux" alt="Make" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="Beonux Shell on niri. Open the launcher and control centre, then switch from Dusk to Porcelain." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install)
- [Requirements](#requirements)
- [Quick Start](#quick-start)

**The beonux-press ecosystem**

- [The beonux-press ecosystem](#the-beonux-press-ecosystem)

**Desktop reference**

- [Capabilities at a glance](#capabilities-at-a-glance)
- [Ecosystem comparison](#ecosystem-comparison)
- [Benchmarks](#benchmarks)
- [Features](#features)
- [Configuration](#configuration)
- [Examples](#examples)

**Operational**

- [When not to use beonux-press](#when-not-to-use-beonux-press)
- [Development](#development)
- [Security](#security)
- [Documentation](#documentation)
- [Stability guarantees](#stability-guarantees)
- [License](#license)

---

## Install

Start with [the fact sheet](fact-sheet/beonux-v0.0.1-fact-sheet.md) and [review guide](reviewers-guide/beonux-v0.0.1-reviewers-guide.md). You can read both in your browser. Clone the kit to work offline.

```sh
git clone --branch feat/v0.0.1 https://github.com/beonux/beonux-press.git
cd beonux-press
```

---

## Requirements

Use a browser for the press kit. Contributors need Git, Make and Python 3. Desktop testing requires a separate Linux test environment.

---

## Quick Start

```sh
make test
make build   # requires TeX Live (pdflatex/lualatex) to recompile PDFs
cat fact-sheet/beonux-v0.0.1-fact-sheet.md
```

Every press artefact ships in **Markdown (`.md`)**, **LaTeX (`.tex`)** using the Beonux document class [tex/beonux-press.cls](tex/beonux-press.cls), and print-ready **PDF (`.pdf`)** modeled on the Beonux Build Workbook and Design Guidelines. Before publishing, verify the release status and ask which build a quoted measurement describes.

---

## The beonux-press ecosystem

Start with the [Beonux website](https://beonux.github.io/) for a desktop tour, or read the [live USB guide](https://github.com/beonux/beonux-iso/blob/main/docs/LIVE-ISO.md) to try it on your hardware.

| Area | Repository | What you’ll find |
| --- | --- | --- |
| Discover | [beonux.github.io](https://github.com/beonux/beonux.github.io) | Explore the website and see how the desktop works. |
| Discover | [beonux-wiki](https://github.com/beonux/beonux-wiki) | Read the handbook, from the first boot to troubleshooting. |
| Install | [beonux-iso](https://github.com/beonux/beonux-iso) | Build live USB media and try the desktop. |
| Install | [beonux-core](https://github.com/beonux/beonux-core) | Inspect the CachyOS image, CPU profiles and verified system files. |
| Install | [beonux-calamares](https://github.com/beonux/beonux-calamares) | Find the configuration and themes for the graphical installer. |
| Desktop | [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | See the Beonux boot splash. |
| Desktop | [beonux-shell](https://github.com/beonux/beonux-shell) | Explore the panel, launcher and controls for the niri desktop. |
| Desktop | [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | Follow the scrolling window manager: a Mac app today, and the start of our own for Beonux. |
| Desktop | [beonux-icons](https://github.com/beonux/beonux-icons) | Browse the icons for the Dusk and Porcelain themes. |
| Desktop | [beonux-fonts](https://github.com/beonux/beonux-fonts) | Get Beonux Sans, its terminal cut and the language fonts. |
| Desktop | [beonux-settings](https://github.com/beonux/beonux-settings) | Find the default shortcuts, terminal settings and session configuration. |
| Desktop | [beonux-ai](https://github.com/beonux/beonux-ai) | Meet the offline assistant, which is off until you turn it on. |
| System | [beonux-decisions](https://github.com/beonux/beonux-decisions) | Read the yes-or-no rules for updates and rollback, and their proofs. |
| Maintenance | [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Check for an update, try it once and choose which system to keep. |
| Maintenance | [beonux-recovery](https://github.com/beonux/beonux-recovery) | Inspect the EFI recovery tools for boot slots and Btrfs snapshots. |
| Project | [beonux-press](https://github.com/beonux/beonux-press) | Find screenshots, artwork and notes for reviewers. |
| Project | [.github](https://github.com/beonux/.github) | Visit the organization profile and find the community guidelines. |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Press kit | Check a claim before publishing it | Review material |
| Website | Preview the tour and follow the build guides | Source preview |
| Desktop | Find an app or switch between Dusk and Porcelain | Recorded on niri |
| System image | Choose a CPU profile and inspect the protected system files | Build recipe |

---

## Ecosystem comparison

| Project | Start here for | What you get | What you need |
| :--- | :---: | :---: | :---: |
| Fact sheet | Checking terminology | Short statements | Version number |
| Review guide | Testing the preview | A hands-on route | An isolated test system |
| Source tree | Checking how it works | Configuration and tests | A specific revision |

See [the comparison](docs/COMPARISON.md) for the evidence and limits.

---

## Benchmarks

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Live USB startup | 60-second goal, no measured result | Record the exact image and hardware |

See [how to measure it](docs/BENCHMARKS.md).

---

## Features

### A desktop you can follow

Open a document. Put your research beside it. Open one more window and niri gives it space without squeezing the first two. That is the easiest way to show why a scrolling desktop feels different.

### A core you can inspect

The CachyOS-based image puts system software on read-only EROFS with dm-verity. Writable Btrfs holds user files and changing state. The boot checks and recovery design need a failed-update demonstration before publication.

### Keep the tools you like

Save a trusted AppImage in `~/Applications`. Check the publisher’s signature or checksum, give the file permission to run and open it. Apps that follow XDG conventions keep preferences in `~/.config` and data in `~/.local/share`. Each app decides which paths it uses. An AppImage runs with your permissions.

For development, the image recipe includes Distrobox and Podman. Create an Arch environment, then use pacman inside it. You can also review and build AUR packages there. The container shares your home directory by default. Treat its packages as software with access to your files.

### Post-quantum protection for SSH

When you connect to a compatible server, the SSH client prefers `mlkem768x25519-sha256`. It combines ML-KEM-768 with X25519 to help protect recorded sessions against future decryption. Older servers can negotiate a fallback, including a classical exchange. Check the negotiated algorithm on a real connection before relying on it. This policy covers SSH key exchange. It makes no promise about disk encryption, web traffic or every app.

[How OpenSSH handles post-quantum key agreement](https://www.openssh.com/pq.html)

---

## Configuration

Use [the brand guide](brand-guidelines/trademark-and-asset-usage.md) for artwork. The [4K desktop tour](https://cloudcdn.pro/beonux-shell/v1/images/demo-0.0.1.gif) shows the running shell with sample apps. Label it as a shell demonstration. It does not show the installer or prove boot speed.

---

## Examples

**Suggested caption** — Beonux Shell in Dusk. The launcher opens above the dock. Switching to Porcelain keeps the same workspaces and pinned apps.

[Download Dusk](https://cloudcdn.pro/beonux-shell/v1/images/desktop-0.0.1.webp) · [Download Porcelain](https://cloudcdn.pro/beonux-shell/v1/images/light-0.0.1.webp)

---

## When not to use beonux-press

Do not use a planned launch date as evidence of release, a build target as a benchmark or an SSH policy as a claim about all applications.

---

## Development

```sh
make test
make build
```

`make build` regenerates semantic `.tex` files from every `.md` source via [scripts/build-docs.py](scripts/build-docs.py) and compiles all 7 PDFs in parallel against [tex/beonux-press.cls](tex/beonux-press.cls). `make test` checks README structure, `.md` / `.tex` / `.pdf` parity, and runs [tests/test_press_kit.py](tests/test_press_kit.py). Verify links, inspect the release feed and record timings from three cold boots. Keep the [draft announcement](press-release/2027-01-01-beonux-v0.0.1-launch.md), [briefing](briefing-deck/beonux-briefing-deck.md) and fact sheet consistent.

---

## Security

Remove personal information, hostnames, keys and notification content from review materials.

Use [beonux-press security policy](SECURITY.md) for vulnerability reports. Keep sensitive findings out of public issues.

---

## Documentation

- [FAQ](faq/beonux-faq.md)
- [Briefing deck](briefing-deck/beonux-briefing-deck.md)
- [Outreach plan](outreach/distro-launch-and-release-plan.md)
- [Artwork and trademark terms](brand-guidelines/trademark-and-asset-usage.md)
- [Desktop tour and full-size screenshots](https://github.com/beonux/beonux-shell/tree/main#see-it-in-action)
- [Beonux organisation](https://github.com/beonux)

---

## Stability guarantees

The kit describes the v0.0.1 preview. Check dates, download availability and hardware results again at publication.

---

## License

The [MIT licence](LICENSE) covers this repository’s original work. The [Beonux Icons licence](https://github.com/beonux/beonux-icons/blob/main/LICENSE) sets separate terms for artwork. Third-party assets retain their own notices.
