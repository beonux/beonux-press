#!/usr/bin/env python3
"""Compare every picture of Beonux in the press room with data/pictures.toml, the list of what was taken from an image.

A picture that the list does not name stops the build. So does a listed one that a page leaves out, that has another
size, or that no run of beonux-core took.
"""

import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from finish_site import picture_size

ROOT = Path(__file__).resolve().parent.parent
GALLERY = {"en": "content/media-gallery.md", "fr": "content/fr/media-gallery.md"}
NAME = re.compile(r"/images/press/([a-z-]+?)-(en|fr)(?:-\d+)?-\d+\.\d+\.\d+\.jpg")
OWN = re.compile(r'(?:src|href)="(/images/[^"]+)"')


def page_faults(root: Path, pictures: dict) -> list[str]:
    """What a gallery shows and the list does not know, and the other way round."""
    found = []
    for language, page in GALLERY.items():
        text = (root / page).read_text(encoding="utf-8")
        shown = set(NAME.findall(text))
        # A picture that exists in one language only is shown in that one.
        listed = {(name, language if language in facts["languages"] else facts["languages"][0]) for name, facts in pictures.items()}
        found += [f"{page}: {name}-{tongue} is not the picture that the list has for this page" for name, tongue in sorted(shown - listed)]
        found += [f"{page}: {name}-{tongue} is in the list, and the page leaves it out" for name, tongue in sorted(listed - shown)]
        found += [f"{page}: {path} is in no list" for path in sorted(set(OWN.findall(text)))]
    return found


def file_faults(root: Path, pictures: dict) -> list[str]:
    """What the press kit packs: each file is there, has its size and names the run that took it."""
    folder = root / "assets/pictures"
    files = {f"{name}-{language}.jpg": facts for name, facts in pictures.items() for language in facts["languages"]}
    found = [f"{name}: no run of beonux-core took it" for name, facts in pictures.items() if not facts["run"]]
    for name, facts in files.items():
        if not (folder / name).is_file():
            found.append(f"assets/pictures/{name} is missing")
        elif picture_size((folder / name).read_bytes()) != (facts["width"], facts["height"]):
            found.append(f"assets/pictures/{name} has another size")
    return found + [f"assets/pictures/{path.name} is in no list" for path in sorted(folder.glob("*")) if path.name not in files]


def main() -> None:
    """Compare the pages and the files with the list."""
    pictures = tomllib.loads((ROOT / "data/pictures.toml").read_text(encoding="utf-8"))["pictures"]
    faults = page_faults(ROOT, pictures) + file_faults(ROOT, pictures)
    if faults:
        raise SystemExit("\n".join(faults))
    print(f"[pictures] {len(pictures)} pictures, each taken from an image.")


if __name__ == "__main__":
    main()
