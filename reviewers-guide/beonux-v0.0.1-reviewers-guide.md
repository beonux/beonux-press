# Review Beonux OS 0.0.1

**Draft.** The final version replaces this one at launch. Contact press@beonux.com before publication.

## Start with the desktop

Use the [live guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) in a virtual machine without physical disks attached. Sign in with the password `beonux`, then choose a new one. Confirming installation erases the selected disk.

1. Start Terminal with **Super + Enter**. Open Files with **Super + Alt + E**.
2. Add a browser. Press **Super + Alt + Left** twice, then **Super + Alt + Right**. Check that each window kept its width.
3. Open the control centre with **Super + Alt + Space**. Compare Dusk and Porcelain on the same display.
4. On an installed test image, compare an AppImage with a project inside Distrobox. Record where each writes its settings.

## Measure what matters

Record the revision, image hash, CPU profile, USB device and firmware. Time three cold starts from choosing the boot entry to typing in the launcher. Publish all three results alongside the 60-second target. Record the sign-in flow separately from the live session.

Use the [release checklist](https://github.com/beonux/beonux-core/blob/main/docs/RELEASE-CHECKS.md) for verification, rollback, network and SSH tests. Mark untested items explicitly. Redact hostnames, keys and personal files from captures.
