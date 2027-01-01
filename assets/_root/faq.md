# Press FAQ

> Direct answers to the questions reporters and reviewers ask most about Beonux OS.

Download the print copy: [Press FAQ PDF](/downloads/files/beonux-faq.pdf) · [TeX](/downloads/files/beonux-faq.tex) · [Markdown](/downloads/files/beonux-faq.md).

## Why try Beonux over Arch or CachyOS?

Try the scrolling desktop first. Open a third app and scroll back to the first without losing window width. Beonux also keeps read-only boot files apart from your project tools.

## Where do user apps go?

Put trusted desktop AppImages into `~/Applications`. Standard XDG apps store settings in `~/.config` and data in `~/.local/share`. For pacman or AUR builds, create an Arch Distrobox container.

## How do updates work?

An update goes beside the version in use, and only when you ask. If a new version does not start, the computer starts the one before. We have tested this in virtual computers. Keep a separate backup of your own files.

## What is missing from 0.0.1?

There is no web browser and no screen reader. NVIDIA cards are not supported yet. Steam and other apps that need the older X11 display system will not open.

You cannot share your screen in a call yet, or type Chinese, Japanese or Korean. The system speaks English and French, and no other language yet.

## Does Beonux phone home?

The first sign-in works without a network. When there is one, Beonux asks time servers for the time and GitHub for updates. The weather is off until you turn it on. Then it comes from Open-Meteo.

Apps come from Flathub, and so does the list of apps after the first sign-in. Music services are asked only if you turn on lyrics or moving covers.

 The assistant is off until you set it up, and its model runs on your own computer. Always inspect both `ss -tulnp` and outbound traffic on your test host.

## What does post-quantum mean here?

OpenSSH prefers `mlkem768x25519-sha256` when talking to modern servers. Older servers still negotiate classic X25519. Other apps and disk encryption use their own separate layers.
