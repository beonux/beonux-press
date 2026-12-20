# Press FAQ

> Direct answers to the five questions reporters and reviewers ask most about Beonux OS.

Download the print copy: [Press FAQ PDF](/downloads/files/beonux-faq.pdf) · [TeX](/downloads/files/beonux-faq.tex) · [Markdown](/downloads/files/beonux-faq.md).

## Why try Beonux over Arch or CachyOS?

Try the scrolling desktop first. Open a third app and scroll back to the first without losing window width. Beonux also keeps read-only boot files apart from your project tools.

## Where do user apps go?

Put trusted desktop AppImages into `~/Applications`. Standard XDG apps store settings in `~/.config` and data in `~/.local/share`. For pacman or AUR builds, create an Arch Distrobox container.

## Can I roll back an update?

Beonux aims to boot your prior slot if a new update fails three times. `beonux-health.service` checks the greeter and core units before blessing the boot. Still keep separate backups of your own files.

## Does Beonux phone home?

First-login seeding runs offline with zero web calls. The optional local AI server binds strictly to loopback (`127.0.0.1:11434`). Always inspect both `ss -tulnp` and outbound traffic on your test host.

## What does post-quantum mean here?

OpenSSH prefers `mlkem768x25519-sha256` when talking to modern servers. Older servers still negotiate classic X25519. Other apps and disk encryption use their own separate layers.
