# Review Beonux OS 0.0.1

**Embargo until 1 January 2027 at 00:00 UTC.** Contact press@beonux.com before publication.

## Start with the desktop

Use the [live guide](https://github.com/beonux/beonux-iso/blob/feat/v0.0.1/docs/LIVE-ISO.md) in a virtual machine without physical disks attached. Close the installer window. Confirming installation erases the selected disk.

1. Start Kitty with **Super + Return**. Open Yazi with **Super + E**.
2. Add a browser. Press **Super + H** twice, then **Super + L**. Point out which windows kept their width.
3. Open the control centre with **Super + A**. Compare Dusk and Porcelain on the same display.
4. On an installed test image, compare an AppImage with a project inside Distrobox. Record where each writes its settings.

## Measure what matters

Record the revision, image hash, CPU profile, USB device and firmware. Time three cold starts from choosing the boot entry to typing in the launcher. Publish all three results alongside the 60-second target. Record the sign-in flow separately from the live session.

Use the [release checklist](https://github.com/beonux/beonux-core/blob/feat/v0.0.1/docs/RELEASE-CHECKS.md) for verification, rollback, network and SSH tests. Mark untested items explicitly. Redact hostnames, keys and personal files from captures.
