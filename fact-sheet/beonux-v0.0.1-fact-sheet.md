# Beonux OS v0.0.1 — Technical Fact Sheet & Spec Sheet

| Specification | Details |
| :--- | :--- |
| **Release Version** | `0.0.1` (Public Launch: January 1, 2027, 00:00 UTC) |
| **License / Price** | Open Source (MIT / GPLv2 kernel) — $0 / £0 / €0 |
| **Base & Kernel** | Arch Linux + `linux-cachyos` (BORE scheduler) |
| **CPU Tiers** | `x86-64-v3` (universal & Apple Intel Macs) · `znver4` (AMD Zen 4/5) |
| **Root Architecture** | Hermetic read-only `EROFS` `/usr` verified by `dm-verity` |
| **User Data Storage** | `Btrfs` (`/home`, `/var`) with LUKS2 + TPM2 support |
| **Updates & Rollback** | `systemd-sysupdate` A/B slots + `beonux-health.service` auto-rollback |
| **Desktop Environment** | Niri scrollable-tiling Wayland compositor + `beonux-shell` (Quickshell) |
| **Theme & Iconography** | Dusk (`#0D0D18`) & Porcelain (`#F3F4F8`) + `beonux-icons` |
| **Applications** | AppImage-first (`~/Applications`, XDG native), `systemd-sysext`, `Distrobox` |
| **Security Posture** | `0` open listening ports (`ss -tulnp`), `nftables`, `AppArmor`, `sudo-rs`, `X25519MLKEM768` PQC SSH |
| **Minimum Hardware** | 3 GB RAM, 30 GB storage, 8 GB+ USB drive (64-bit UEFI) |
| **Recommended Hardware** | 8 GB+ RAM, 50 GB+ NVMe SSD, stable internet |
