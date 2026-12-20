# Reviewer's guide

> Follow our embargoed evaluation route to test Niri, themes, AppImages, Distrobox, and cold boot times.

## Embargo and downloads

**Embargo until 1 January 2027 at 00:00 UTC.:** Email press@beonux.com before publication.

- [Reviewer's Guide PDF](/downloads/files/beonux-v0.0.1-reviewers-guide.pdf) (Dusk cover, 2 pages)
- [LaTeX source (.tex)](/downloads/files/beonux-v0.0.1-reviewers-guide.tex) · [Markdown (.md)](/downloads/files/beonux-v0.0.1-reviewers-guide.md)

## Hands-on test route

Boot the Live ISO in a clean VM or on spare bare metal. Close the installer unless you plan to wipe the chosen disk.

1. Open Kitty with **Super + Return** and Yazi with **Super + E**.
2. Add a browser, press **Super + H** twice, then **Super + L** to watch windows hold their width.
3. Press **Super + A** and compare Dusk and Porcelain on the same screen.
4. Compare an AppImage in `~/Applications` with an Arch Distrobox project and check where each writes settings.

## Measure what matters

Record the commit hash, image SHA-256, CPU tier, USB model, and firmware version. Time three cold boots from the boot menu until the launcher accepts text. Share all three times beside our 60-second goal. Hide host names, keys, and personal files before sharing captures.
