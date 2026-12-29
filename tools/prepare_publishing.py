#!/usr/bin/env python3
"""Make a built site ready for Cloudflare: the last step of the build.

Use: prepare_publishing.py [folder of the built site, public if not given].
Cloudflare shows 404.html for an address that does not exist, in the language
of the folder above it. The generator writes that page elsewhere, adds empty
copies of feeds and lists to every folder, and describes services that this
site does not have. Standard library only.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# One of each at the root is enough.
ONE_IS_ENOUGH = ("manifest.json", "robots.txt", "rss.xml", "sitemap.xml")
# Empty, or about a service that does not exist.
UNTRUE = ("humans.txt", ".well-known/ai-plugin.json", ".well-known/mcp.json")


def remove_leftovers(site: Path) -> None:
    """Remove what the generator adds and nobody can use."""
    for name in ONE_IS_ENOUGH:
        for copy in [file for file in site.glob(f"*/**/{name}") if file.is_file()]:
            copy.unlink()
    for file in [*site.rglob("news-sitemap.xml"), *(site / name for name in UNTRUE)]:
        file.unlink(missing_ok=True)


def add_hosting_files(site: Path, root: Path) -> None:
    """Add the pages for lost visitors, the security contact, the headers and the list of files that stay here."""
    for folder in (site, site / "fr"):
        shutil.copyfile(folder / "404/index.html", folder / "404.html")
    (site / ".well-known").mkdir(exist_ok=True)
    for source, targets in (
        ("security-contact.txt", ("security.txt", ".well-known/security.txt")),
        ("worker-headers", ("_headers",)),
        ("worker-ignore", (".assetsignore",)),
    ):
        for target in targets:
            shutil.copyfile(root / "assets" / source, site / target)


def main() -> int:
    """Prepare the folder. A missing page or file stops the build."""
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    remove_leftovers(site)
    add_hosting_files(site, ROOT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
