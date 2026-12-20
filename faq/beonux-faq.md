# Beonux OS — Frequently Asked Questions

### Why choose Beonux over standard CachyOS or Arch?
CachyOS is a fantastic mutable rolling distribution. Beonux takes CachyOS's CPU-tuned kernel and packages and wraps them in a verified, read-only `EROFS` + `dm-verity` A/B root with one cohesive Niri + `beonux-shell` desktop — eliminating system drift and broken updates.

### How do I install extra applications on an immutable `/usr`?
1. **Desktop GUI apps:** AppImage-first (`~/Applications`), preserving native XDG user data and clean desktop integration without Flatpak runtime bloat.
2. **CLI & AUR packages:** `Distrobox` (`podman`) gives you full `pacman` and AUR access inside your home directory.
3. **System extensions:** `systemd-sysext` overlays signed layers cleanly onto `/usr` across A/B updates.

### What happens if an update fails to boot?
`systemd-boot` and `beonux-health.service` automatically detect boot failure and roll back to the last known-good slot.

### Does Beonux collect telemetry?
Zero. Beonux ships with zero telemetry, zero listening ports (`ss -tulnp` clean), `nftables` default-deny firewall, and `AppArmor` enabled.
