#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Package Beonux media resources ZIP bundles (Anthropic media-kit structure) + SHA256SUMS."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "downloads"
FONTS, CLASS = ROOT / "assets/_root/fonts", ROOT / "tex/beonux-press.cls"

DOCS = [
    "press-release/beonux-v0.0.1-launch",
    "press-release/beonux-v0.0.1-launch-fr",
    "fact-sheet/beonux-v0.0.1-fact-sheet",
    "reviewers-guide/beonux-v0.0.1-reviewers-guide",
    "faq/beonux-faq",
    "briefing-deck/beonux-briefing-deck",
    "brand-guidelines/trademark-and-asset-usage",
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


def documents() -> list[Path]:
    """Every document in its three forms."""
    return [ROOT / f"{base}{kind}" for base in DOCS for kind in (".pdf", ".tex", ".md")]


def add_assets(zf: zipfile.ZipFile, folder: str, assets: list[tuple[str, str]]) -> None:
    """Logos or pictures, under the names of the kit."""
    for name, source in assets:
        add_zip(zf, f"{folder}/{name}", ROOT / source)


def add_documents(zf: zipfile.ZipFile, folder: str) -> None:
    """The documents, with the class and the fonts that LaTeX needs for them."""
    add_zip(zf, f"{folder}/tex/{CLASS.name}", CLASS)
    for font in sorted((ROOT / "tex/fonts").glob("BeonuxSans*.ttf")):
        zf.write(font, f"{folder}/tex/fonts/{font.name}")
    zf.write(FONTS / "OFL-Beonux-Sans.txt", f"{folder}/tex/fonts/OFL.txt")
    for path in documents():
        add_zip(zf, f"{folder}/{path.parent.name}/{path.name}", path)


def add_everything(zf: zipfile.ZipFile) -> None:
    """The whole press kit in one file."""
    folder = "Beonux media resources"
    for face in sorted((*FONTS.glob("beonux-*.ttf"), *FONTS.glob("beonux-*.woff2"), *FONTS.glob("OFL-Beonux-*.txt"))):
        if not face.stem.endswith("-latin"):  # cut down to the letters of this website
            zf.write(face, f"{folder}/Typography/{face.name}")
    add_assets(zf, folder, LOGOS + SCREENSHOTS)
    add_documents(zf, f"{folder}/4 Press documents")


BUNDLES = {
    "logos": lambda zf: add_assets(zf, "Beonux logos", LOGOS),
    "screenshots": lambda zf: add_assets(zf, "Beonux visuals", SCREENSHOTS),
    "documents": lambda zf: add_documents(zf, "Beonux press documents"),
    "press-kit": add_everything,
}


def build_bundles() -> None:
    """The single files, four bundles, and the checksum of each bundle and PDF."""
    files = OUT / "files"
    files.mkdir(parents=True, exist_ok=True)
    for path in (*filter(Path.is_file, documents()), CLASS):
        (files / path.name).write_bytes(path.read_bytes())
    for name, fill in BUNDLES.items():
        with zipfile.ZipFile(OUT / f"beonux-{name}-0.0.1.zip", "w", compression=zipfile.ZIP_DEFLATED) as zf:
            fill(zf)
    sums = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(OUT)}"
            for path in sorted((*OUT.glob("*.zip"), *files.glob("*.pdf")))]
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(f"[package-media-kit] Built {len(BUNDLES)} ZIP bundles + {len(sums)} SHA-256 entries in {OUT}")


if __name__ == "__main__":
    build_bundles()
