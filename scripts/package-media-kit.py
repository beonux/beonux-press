#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Package Beonux media resources ZIP bundles (Anthropic media-kit structure) + SHA256SUMS."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "downloads"

DOCS = [
    "press-release/beonux-v0.0.1-launch",
    "press-release/beonux-v0.0.1-launch-fr",
    "fact-sheet/beonux-v0.0.1-fact-sheet",
    "reviewers-guide/beonux-v0.0.1-reviewers-guide",
    "faq/beonux-faq",
    "briefing-deck/beonux-briefing-deck",
    "brand-guidelines/trademark-and-asset-usage",
    "outreach/distro-launch-and-release-plan",
]

LOGOS = [
    ("1 Beonux wordmark/SVG/beonux-wordmark-white.svg", "assets/beonux-wordmark-white.svg"),
    ("1 Beonux wordmark/SVG/beonux-wordmark-black.svg", "assets/beonux-wordmark-black.svg"),
    ("1 Beonux wordmark/PNG/beonux-wordmark-white.png", "assets/beonux-wordmark-white.png"),
    ("1 Beonux wordmark/PNG/beonux-wordmark-black.png", "assets/beonux-wordmark-black.png"),
    ("2 Beonux symbol/SVG/beonux-symbol-white.svg", "assets/beonux-symbol-white.svg"),
    ("2 Beonux symbol/SVG/beonux-symbol-black.svg", "assets/beonux-symbol-black.svg"),
    ("2 Beonux symbol/PNG/beonux-symbol-white.png", "assets/beonux-symbol-white.png"),
    ("2 Beonux symbol/PNG/beonux-symbol-black.png", "assets/beonux-symbol-black.png"),
]

SCREENSHOTS = [
    ("3 Desktop & boot visuals/screen-desktop.jpg", "assets/screen-desktop.jpg"),
    ("3 Desktop & boot visuals/screen-launcher.jpg", "assets/screen-launcher.jpg"),
    ("3 Desktop & boot visuals/screen-files.jpg", "assets/screen-files.jpg"),
    ("3 Desktop & boot visuals/plymouth-dusk.png", "assets/plymouth-dusk.png"),
    ("3 Desktop & boot visuals/plymouth-porcelain.png", "assets/plymouth-porcelain.png"),
    ("3 Desktop & boot visuals/wallpaper-dark.jpg", "assets/wallpaper-dark.jpg"),
    ("3 Desktop & boot visuals/wallpaper-light.jpg", "assets/wallpaper-light.jpg"),
    ("3 Desktop & boot visuals/beonux-demo.gif", "assets/beonux-demo.gif"),
]


def add_zip(zf: zipfile.ZipFile, arcname: str, src: Path) -> None:
    """Function `add_zip`."""
    if src.is_file():
        zf.write(src, arcname)


def build_bundles() -> None:
    """Function `build_bundles`."""
    OUT.mkdir(parents=True, exist_ok=True)

    # Copy individual PDFs, TeX, CLS, and Markdown into public/downloads/files/
    files_dir = OUT / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    for base in DOCS:
        for ext in (".pdf", ".tex", ".md"):
            src = ROOT / f"{base}{ext}"
            if src.is_file():
                (files_dir / src.name).write_bytes(src.read_bytes())
    cls_src = ROOT / "tex/beonux-press.cls"
    (files_dir / cls_src.name).write_bytes(cls_src.read_bytes())

    # 1. Logos ZIP
    logos_zip = OUT / "beonux-logos-0.0.1.zip"
    with zipfile.ZipFile(logos_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arc, rel in LOGOS:
            add_zip(zf, f"Beonux logos/{arc}", ROOT / rel)

    # 2. Screenshots & Wallpapers ZIP
    screens_zip = OUT / "beonux-screenshots-0.0.1.zip"
    with zipfile.ZipFile(screens_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arc, rel in SCREENSHOTS:
            add_zip(zf, f"Beonux visuals/{arc}", ROOT / rel)

    # 3. Documents ZIP (PDF + TeX + CLS + Markdown)
    docs_zip = OUT / "beonux-documents-0.0.1.zip"
    with zipfile.ZipFile(docs_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        add_zip(zf, "Beonux press documents/tex/beonux-press.cls", cls_src)
        for font in sorted((ROOT / "tex/fonts").glob("BeonuxSans*.ttf")):
            zf.write(font, f"Beonux press documents/tex/fonts/{font.name}")
        zf.write(ROOT / "assets/_root/fonts/OFL-Beonux-Sans.txt", "Beonux press documents/tex/fonts/OFL.txt")
        for base in DOCS:
            for ext in (".pdf", ".tex", ".md"):
                src = ROOT / f"{base}{ext}"
                add_zip(zf, f"Beonux press documents/{src.parent.name}/{src.name}", src)

    # 4. Complete All-in-One Press Kit ZIP (Anthropic media resources structure)
    full_zip = OUT / "beonux-press-kit-0.0.1.zip"
    with zipfile.ZipFile(full_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        fonts = ROOT / "assets/_root/fonts"
        for face in sorted((*fonts.glob("beonux-*.ttf"), *fonts.glob("beonux-*.woff2"), *fonts.glob("OFL-Beonux-*.txt"))):
            if face.stem.endswith("-latin"):
                continue  # cut down to the letters of this website
            zf.write(face, f"Beonux media resources/Typography/{face.name}")
        for arc, rel in LOGOS:
            add_zip(zf, f"Beonux media resources/{arc}", ROOT / rel)
        for arc, rel in SCREENSHOTS:
            add_zip(zf, f"Beonux media resources/{arc}", ROOT / rel)
        add_zip(zf, "Beonux media resources/4 Press documents/tex/beonux-press.cls", cls_src)
        for font in sorted((ROOT / "tex/fonts").glob("BeonuxSans*.ttf")):
            zf.write(font, f"Beonux media resources/4 Press documents/tex/fonts/{font.name}")
        zf.write(ROOT / "assets/_root/fonts/OFL-Beonux-Sans.txt", "Beonux media resources/4 Press documents/tex/fonts/OFL.txt")
        for base in DOCS:
            for ext in (".pdf", ".tex", ".md"):
                src = ROOT / f"{base}{ext}"
                add_zip(zf, f"Beonux media resources/4 Press documents/{src.parent.name}/{src.name}", src)

    # Generate SHA256SUMS for every bundle and PDF
    checksum_lines: list[str] = []
    for path in sorted(list(OUT.glob("*.zip")) + list(files_dir.glob("*.pdf"))):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        checksum_lines.append(f"{digest}  {path.relative_to(OUT)}")
    (OUT / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    print(f"[package-media-kit] Built 4 ZIP bundles + {len(checksum_lines)} SHA-256 entries in {OUT}")


if __name__ == "__main__":
    build_bundles()
