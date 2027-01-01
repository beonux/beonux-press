<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-press</h1>

<p align="center">
  Facts, pictures and documents about Beonux for journalists and reviewers, and the source of <a href="https://media.beonux.com/">media.beonux.com</a>.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-press/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-press/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-press"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="DEVELOPMENT.md"><img src="https://img.shields.io/badge/docs-guide-393D8F?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-press"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-press?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="https://www.bestpractices.dev/projects/19070"><img src="https://img.shields.io/cii/percentage/19070?style=for-the-badge&amp;label=OpenSSF%20Best%20Practices&amp;logo=openssf" alt="OpenSSF Best Practices" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue.svg?style=for-the-badge" alt="License: MIT OR Apache-2.0" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/ssg%200.0.77-93450a.svg?style=for-the-badge&amp;logo=rust" alt="ssg 0.0.77" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="The Beonux desktop: the launcher and the control centre open, then the look changes from dark to light. Recorded before Beonux had its own window manager." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install): clone the source
- [Requirements](#requirements): the tools for the site and for the documents
- [Quick Start](#quick-start): read the facts, or open the site on your computer

**The beonux-press ecosystem**

- [The beonux-press ecosystem](#the-beonux-press-ecosystem): every Beonux repository and what it is for

**Website reference**

- [Capabilities at a glance](#capabilities-at-a-glance): what the kit offers today
- [Ecosystem comparison](#ecosystem-comparison): which Beonux site answers which question
- [Benchmarks](#benchmarks): what is checked, and on what
- [Features](#features): the documents, the pictures and the press website
- [Configuration](#configuration): where to change what
- [Examples](#examples): a caption that is ready to print

**Operational**

- [When not to use beonux-press](#when-not-to-use-beonux-press): what the kit does not prove
- [Development](#development): the commands, one by one
- [Security](#security): what to remove before you publish
- [Documentation](#documentation): every document of the kit
- [Stability guarantees](#stability-guarantees): what may still change
- [License](#license)

---

## Install

```sh
git clone https://github.com/beonux/beonux-press.git
cd beonux-press
```

You can also read [the fact sheet](fact-sheet/beonux-v0.0.1-fact-sheet.md) and [the review guide](reviewers-guide/beonux-v0.0.1-reviewers-guide.md) here, without a copy.

---

## Requirements

To read the kit, a browser is enough. To build it:

- Git and Make
- Python 3.12 or newer, with its standard library only
- [`ssg`](https://crates.io/crates/ssg) 0.0.77, the site generator (`cargo install ssg --locked --version 0.0.77`)
- Google Chrome or Chromium, for the checks that open every page
- TeX Live, only to make the PDF files again

---

## Quick Start

```sh
make test
python3 -m http.server 8002 --directory public --bind 127.0.0.1
```

Open [the local press site](http://127.0.0.1:8002/). Stop the server with Ctrl + C.

---

## The beonux-press ecosystem

Start with the [Beonux website](https://beonux.com/) for a tour of the desktop, or read the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) to try it on your computer.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [beonux.github.io](https://github.com/beonux/beonux.github.io) | The website, beonux.com. | Discover |
| [beonux-wiki](https://github.com/beonux/beonux-wiki) | The handbook, from the first start to troubleshooting. | Discover |
| [beonux-typography](https://github.com/beonux/beonux-typography) | How Beonux uses type, as a website in English and French. | Discover |
| [beonux-core](https://github.com/beonux/beonux-core) | The system image, its installer and its image tests. | Install |
| [beonux-mac](https://github.com/beonux/beonux-mac) | A Mac app that puts Beonux beside macOS. In preparation. | Install |
| [beonux-iso](https://github.com/beonux/beonux-iso) | The earlier builder of a live USB key. Archived: beonux-core does this now. | Install |
| [beonux-calamares](https://github.com/beonux/beonux-calamares) | The earlier graphical installer. Archived: beonux-core does this now. | Install |
| [beonux-shell](https://github.com/beonux/beonux-shell) | The top bar, dock, launcher, control centre and lock screen. | Desktop |
| [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | The window manager of Beonux, and a Mac app with the same layout. | Desktop |
| [beonux-settings](https://github.com/beonux/beonux-settings) | System Settings, one app for every setting. | Desktop |
| [beonux-ai](https://github.com/beonux/beonux-ai) | The offline assistant, off until you turn it on. | Desktop |
| [beonux-fonts](https://github.com/beonux/beonux-fonts) | Beonux Sans, its terminal cut, and fonts for other languages. | Desktop |
| [beonux-icons](https://github.com/beonux/beonux-icons) | The icons, for light and dark. | Desktop |
| [beonux-wallpapers](https://github.com/beonux/beonux-wallpapers) | The wallpapers, each for light and dark. | Desktop |
| [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | The picture while the computer starts. | Desktop |
| [beonux-common](https://github.com/beonux/beonux-common) | The code that the Beonux apps share. In preparation. | Apps |
| [beonux-preview](https://github.com/beonux/beonux-preview) | Pictures and PDF files. In preparation. | Apps |
| [beonux-video](https://github.com/beonux/beonux-video) | Video Player. In preparation. | Apps |
| [beonux-music](https://github.com/beonux/beonux-music) | Audio Player. In preparation. | Apps |
| [beonux-terminal](https://github.com/beonux/beonux-terminal) | Terminal, for people who type commands. In preparation. | Apps |
| [beonux-calculator](https://github.com/beonux/beonux-calculator) | Calculator, with exact fractions, units and a list of sums. In preparation. | Apps |
| [beonux-calendar](https://github.com/beonux/beonux-calendar) | Calendar, kept in one file on the computer. In preparation. | Apps |
| [beonux-clock](https://github.com/beonux/beonux-clock) | Clock: world times, alarms, a stopwatch and timers. In preparation. | Apps |
| [beonux-qr](https://github.com/beonux/beonux-qr) | QR codes, as a Rust library. | System |
| [beonux-passkey](https://github.com/beonux/beonux-passkey) | Passkeys kept on the computer. In preparation. | System |
| [beonux-decisions](https://github.com/beonux/beonux-decisions) | The rules for updates and for going back, with their proofs. | System |
| [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Updates: look for one, try it, keep it or go back. | Maintenance |
| [beonux-recovery](https://github.com/beonux/beonux-recovery) | Tools that repair a computer that does not start. | Maintenance |
| [beonux-press](https://github.com/beonux/beonux-press) | Pictures, artwork and facts for reviewers. | Project |
| [beonux-inventory](https://github.com/beonux/beonux-inventory) | Search everything that Beonux is made of. | System |
| [beonux-i18n](https://github.com/beonux/beonux-i18n) | The words of every translation, their style rules and one check. | Project |
| [.github](https://github.com/beonux/.github) | The page of the organisation and the rules of the community. | Project |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Documents | Six documents for the press and a plan for outreach, each as Markdown, LaTeX and PDF. Two are in French too | In the source |
| Press website | Every page in English and French, light and dark | In the source |
| Press kit | ZIP files of the documents, logos and screenshots, with checksums | Made by the build |
| Desktop pictures | The real desktop in light and dark, English and French | Taken from a test image, and again from the one of the release |
| Publication | media.beonux.com | Waits for the signed image |

---

## Ecosystem comparison

Three websites, one question each.

| Project | Question | For | Address |
| :--- | :---: | :---: | :---: |
| **beonux-press** | What can I print? | Journalists and reviewers | media.beonux.com |
| beonux.github.io | What is Beonux? | Everyone | beonux.com |
| beonux-wiki | How do I do it? | People who use it | docs.beonux.com |

See [`docs/COMPARISON.md`](docs/COMPARISON.md) for which document to open first.

---

## Benchmarks

The table shows what the checks cover. No speed of Beonux itself is claimed here.

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Pages that pass the layout and reading check | All, or the check fails | `make test` |
| Controls wide and high enough for a finger | All, or the check fails | Phone and tablet sizes in Chrome |
| Python lines run by the tests | All, or the check fails | `make coverage` |

See [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) for how to measure it and for earlier results.

---

## Features

### Documents that agree with each other

The Markdown file is the source. The LaTeX file is made from it, and the PDF from that. The check stops when the three no longer match.

### Pictures you may use

The [brand guide](brand-guidelines/trademark-and-asset-usage.md) says how to use the name, the mark and the pictures. A desktop picture shows the shell with sample apps. It does not show the installer, and it proves no speed.

### A press website

The same facts, in English and French, with search and the files to download. It is made from [`content/`](content/index.md).

---

## Configuration

| Change | File |
| :--- | :--- |
| A document | its `.md` file, for example [the fact sheet](fact-sheet/beonux-v0.0.1-fact-sheet.md) |
| Look of the PDF files | [`tex/beonux-press.cls`](tex/beonux-press.cls) |
| Text of the website | [`content/`](content/index.md), and [`content/fr/`](content/fr/index.md) for French |
| Name, address and languages of the website | [`ssg.toml`](ssg.toml) |

`public/`, `assets/_root/` and the `.tex` files are made by the build. Do not edit them.

---

## Examples

A caption: "Beonux Shell in the dark look. The launcher opens above the dock."

The pictures it goes with: [dark](https://cloudcdn.pro/beonux-shell/v1/images/desktop-0.0.1.webp) and [light](https://cloudcdn.pro/beonux-shell/v1/images/light-0.0.1.webp).

---

## When not to use beonux-press

- As proof of a release: version 0.0.1 is not out yet.
- As a measurement: a goal in the kit is a goal, not a result.
- To learn how to use Beonux: read the [handbook](https://github.com/beonux/beonux-wiki).

---

## Development

```sh
make search     # bring the search index and the copies up to date
make site       # write the website into public/
make build      # make the LaTeX and PDF files again, needs TeX Live
make test       # check, run the tests, build and check every page
make coverage   # fail when a line of a program is not run by a test
```

Shell scripts and the programs in `scripts/browser/` are not measured by `make coverage`.

---

## Security

Before you publish a picture of your own test, remove names, addresses, keys and messages from it.

Report vulnerabilities according to [`SECURITY.md`](SECURITY.md). Keep the details out of public issues.

---

## Documentation

- [Fact sheet](fact-sheet/beonux-v0.0.1-fact-sheet.md)
- [Review guide](reviewers-guide/beonux-v0.0.1-reviewers-guide.md)
- [Questions and answers](faq/beonux-faq.md)
- [Draft announcement](press-release/beonux-v0.0.1-launch.md)
- [Briefing deck](briefing-deck/beonux-briefing-deck.md)
- [Outreach plan](outreach/distro-launch-and-release-plan.md)
- [Brand guide](brand-guidelines/trademark-and-asset-usage.md)
- [Contributing](CONTRIBUTING.md)
- [What comes from other people](docs/DEPENDENCIES.md)
- [Check who signed it](docs/VERIFYING.md)

---

## Stability guarantees

Version 0.0.1 is in preparation. The site is published when the signed Beonux image is ready, and it has no date yet. Check dates, downloads and hardware again before you print.

---

## License

Our own work in this repository is under [MIT or Apache-2.0](LICENSE), at your option. The [Beonux Icons licence](https://github.com/beonux/beonux-icons/blob/main/LICENSE) sets the terms of the artwork. Work by others keeps its own notice.
