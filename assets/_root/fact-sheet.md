# Technical fact sheet

> Check exact Beonux OS 0.0.1 specs, processors, and security facts before going to print.

## Download formats

- [Technical Fact Sheet PDF](/downloads/files/beonux-v0.0.1-fact-sheet.pdf) (A4, 1 page)
- [LaTeX source (.tex)](/downloads/files/beonux-v0.0.1-fact-sheet.tex) · [Markdown (.md)](/downloads/files/beonux-v0.0.1-fact-sheet.md)

## Core stack at a glance

Beonux lets you change your daily apps while keeping the base system steady.

| Area | How Beonux builds it | What reviewers should test |
| --- | --- | --- |
| Read-only core | Arch, CachyOS kernel, EROFS + `dm-verity` `/usr`, Btrfs `/home` and `/var` | Active verity mount, root hash check, LUKS2 |
| Scrolling desktop | Our own window manager on Wayland, Beonux Shell (Dusk & Porcelain), Beonux Icons, Terminal, Files | Display scaling, input feel, sleep and wake |
| User apps | AppImages in `~/Applications`, Arch tools in Distrobox with Podman | File paths, XDG folders, container access |

## Hardware profiles and recovery

Beonux 0.0.1 is one image, `beonux-v3_0.0.1.raw.zst`. It is for most Intel and AMD PCs. NVIDIA cards are not supported yet. Intel Macs are not tested yet.

Our live USB target is a ready desktop within 60 seconds. Test each Intel Mac model on its own, and note that A/B fail tests need live checks.

## Privacy and security

OpenSSH prefers `mlkem768x25519-sha256` with safe fallback for older hosts. Fresh boots target zero open ports (`ss -tulnp`), with `nftables` dropping unknown inbound traffic. The assistant is off until you set it up, and its model runs on your own computer.
