# Beonux OS v0.0.1 — Embargoed Reviewer's Guide

**Embargo Lift:** January 1, 2027 at 00:00 UTC  
**Press Contact:** `press@beonux.com`

## 1. Quick Boot (60 Seconds via Live USB)
1. Flash the `beonux-iso` image to an 8 GB+ USB drive (`dd`, Rufus in ISO mode, balenaEtcher, or Ventoy).
2. Verify SHA-256 checksum before booting.
3. Boot into the centered `b` Plymouth splash (press `Esc` at any time for TUI logs).
4. Explore the Niri + `beonux-shell` Live Wayland session without touching your internal drive.

## 2. Key Scenarios to Test
1. **Zero-Port & Verity Verification:** Open Kitty (`Mod+Return`) and run `beonux-ctl status` and `ss -tulnp` (confirm `0` listening ports and active `dm-verity`).
2. **Scrollable Tiling & Launcher:** Open the Dusk launcher (`Mod+D`), tile Kitty and Yazi side by side, and inspect the Dusk overview (`Mod+Tab`).
3. **AppImage + Distrobox Workflow:** Drop any `.AppImage` into `~/Applications`, or launch an Arch/AUR container via `distrobox create` without modifying `/usr`.
4. **A/B Atomic Update & Rollback:** Run `beonux-update` (or inspect `bootctl status`) to see dual A/B slots and `beonux-health.service`.
5. **Cross-Hardware Compatibility:** Test on both modern AMD/Intel desktops (`znver4` / `x86-64-v3`) and Apple Intel hardware (e.g., MacBook Air 2019).
