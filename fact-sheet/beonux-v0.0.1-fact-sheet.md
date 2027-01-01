# Beonux OS 0.0.1 at a glance

Beonux is a Linux desktop for people who want to change their tools while keeping the base system steady. Version 0.0.1 brings together three ideas.

| What you can explore | How it works | What needs testing |
| --- | --- | --- |
| A read-only core | Arch Linux, the CachyOS kernel, EROFS and dm-verity for `/usr`, writable Btrfs for `/home` and `/var` | Active verification, trust in the root hash and encryption on a running image |
| A scrolling desktop | Our own window manager on Wayland, Beonux Shell derived from Dux, Dusk and Porcelain, Beonux Icons, Terminal and Files | Display scaling, input, suspend and resume on each device |
| Your own apps | AppImages in `~/Applications`, Arch tooling in a Distrobox container using Podman | App permissions, data paths and access to the shared home folder |

## Hardware and recovery

Beonux 0.0.1 is one image, beonux-v3_0.0.1.raw.zst, for Intel and AMD machines with the x86-64-v3 instructions. NVIDIA cards are not supported yet. Test each Intel Mac model separately. The live USB goal is a usable desktop within 60 seconds. The systemd-boot A/B design depends on working slots and a health check before boot approval. Automatic recovery is pending validation.

## Privacy and security

Key parts of Beonux are written in Rust, a language that prevents many memory errors. OpenSSH prefers the hybrid `mlkem768x25519-sha256` exchange. Servers may negotiate a fallback. Zero listening sockets at first sign-in is a test target. The assistant is off until you set it up, and its model runs on your own computer. Inspect outbound traffic separately.

[Release checks and methodology](https://github.com/beonux/beonux-core/blob/main/docs/RELEASE-CHECKS.md) · [Review guide](../reviewers-guide/beonux-v0.0.1-reviewers-guide.md)
