# Technical fact sheet

> Check exact Beonux OS 0.0.1 specs, CPU profiles, and security facts before going to print.

## Download formats

- [Technical Fact Sheet PDF](/downloads/files/beonux-v0.0.1-fact-sheet.pdf) (Porcelain cover, 2 pages)
- [LaTeX source (.tex)](/downloads/files/beonux-v0.0.1-fact-sheet.tex) · [Markdown (.md)](/downloads/files/beonux-v0.0.1-fact-sheet.md)

## Core stack at a glance

Beonux lets you change your daily apps while keeping the base system steady.

| Area | How Beonux builds it | What reviewers should test |
| --- | --- | --- |
| Read-only core | Arch, CachyOS kernel, EROFS + `dm-verity` `/usr`, Btrfs `/home` and `/var` | Active verity mount, root hash check, LUKS2 |
| Scrolling desktop | Niri on Wayland, Beonux Shell (Dusk & Porcelain), Beonux Icons, Kitty, Yazi | Display scaling, input feel, sleep and wake |
| User apps | AppImages in `~/Applications`, Arch tools in Distrobox with Podman | File paths, XDG folders, container access |

## Hardware profiles and recovery

We build two main CPU tiers. `x86-64-v3` is for most Intel and AMD PCs. Intel Macs, such as the 2019 MacBook Air, are not tested yet. `znver4` targets AMD Zen 4 and 5 chips.

Our live USB target is a ready desktop within 60 seconds. Test each Intel Mac model on its own, and note that A/B fail tests need live checks.

## Privacy and security

OpenSSH prefers `mlkem768x25519-sha256` with safe fallback for older hosts. Fresh boots target zero open ports (`ss -tulnp`), with `nftables` dropping unknown inbound traffic. The optional local AI server binds strictly to loopback (`127.0.0.1:11434`).
