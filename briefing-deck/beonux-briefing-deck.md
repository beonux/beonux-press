# Beonux OS v0.0.1 — Guided Briefing Deck

---
## Slide 1: The Problem
Linux users today choose between **fast, mutable rolling distros** (that eventually drift or break) and **slow, heavy immutable distros** (tied to generic `x86-64-v1` baselines and Flatpak runtimes).

---
## Slide 2: The Beonux Solution
**One desktop. Two CPU tiers. Zero drift.**
- CachyOS-tuned kernel (`x86-64-v3` + `znver4`)
- Verified read-only `EROFS` + `dm-verity` `/usr`
- Automatic A/B rollback (`systemd-boot` + `beonux-health`)

---
## Slide 3: Calm Wayland Workspace
- **Niri** scrollable tiling compositor
- **beonux-shell** (Quickshell) in **Dusk & Porcelain**
- **beonux-icons** crafted from a single vector source

---
## Slide 4: Practical Extensibility
- **AppImage-first** for desktop apps (XDG native)
- **Distrobox** for full `pacman` + AUR in `$HOME`
- **systemd-sysext** for signed `/usr` extensions
