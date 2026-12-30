#!/usr/bin/env python3
"""Finish a built site: name its headings, tidy its addresses and check the links inside it.

Use: finish_site.py [folder of the built site, public if not given]. The
generator writes headings without a name, so a link to a section would open the
top of the page. The names are those that tools/build_search.py gives. It also
lists the page for lost visitors in the site maps, and ends the addresses of
translations in index.html, which the page itself never does. Pictures written in
Markdown have no size, so the text below them would jump when they arrive.
Standard library only.
"""

from __future__ import annotations

import re
import struct
import sys
from html import unescape
from pathlib import Path
from posixpath import join, normpath
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).parent))

from build_search import slugify

HEADING = re.compile(r"<(h[23])((?:\s[^>]*)?)>(.*?)</\1>", re.DOTALL)
NAME = re.compile(r"""\sid=["']?([^"'\s>]+)""")
LINK = re.compile(r"""<a\b[^>]*?\shref=["']([^"']+)["']""")
PICTURE = re.compile(r'<img src="(/images/[^"]+)"(?![^>]*\swidth=)')
# The first bytes of the part of a JPEG that holds its height and width, for a picture of three colours.
JPEG_SIZE = re.compile(rb"\xff[\xc0-\xc2]\x00\x11\x08(.{4})", re.DOTALL)
SVG_SIZE = re.compile(rb'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"')
ELSEWHERE = re.compile(r"(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)


def name_headings(page: str) -> str:
    """Give each second and third level heading without a name the name of its words."""
    taken = set(NAME.findall(page))

    def named(match: re.Match[str]) -> str:
        tag, attributes, words = match.groups()
        slug = slugify(unescape(re.sub(r"<[^>]+>", "", words)).strip())
        if NAME.search(attributes) or not slug or slug in taken:
            return match[0]
        taken.add(slug)
        return f'<{tag}{attributes} id="{slug}">{words}</{tag}>'

    return HEADING.sub(named, page)


def picture_size(data: bytes) -> tuple[int, int]:
    """Width and height of a PNG, a JPEG or an SVG. Any other file stops the build."""
    if data.startswith(b"\x89PNG"):
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        height, width = struct.unpack(">HH", JPEG_SIZE.search(data)[1])
        return width, height
    width, height = SVG_SIZE.search(data).groups()
    return round(float(width)), round(float(height))


def size_pictures(page: str, site: Path) -> str:
    """Give each picture its size. The first is fetched before the others, which wait until a reader comes near."""
    first = PICTURE.search(page)

    def sized(match: re.Match[str]) -> str:
        width, height = picture_size((site / match[1].lstrip("/")).read_bytes())
        turn = 'fetchpriority="high"' if match.start() == first.start() else 'loading="lazy"'
        return f'{match[0]} width="{width}" height="{height}" {turn}'

    return PICTURE.sub(sized, page)


def tidy_page(page: str) -> str:
    """Give the links to the translations of a page the address that the page names as its own."""
    return re.sub(
        r"<link\b[^>]*\shreflang=[^>]*>",
        lambda tag: tag[0].replace("/index.html", "/"),
        page,
    )


def tidy_map(text: str) -> str:
    """Take the page for lost visitors out of a site map, and the ends that its addresses do not need."""
    text = re.sub(
        r"\s*<url>(?:(?!</url>).)*?/404/(?:(?!</url>).)*</url>",
        "",
        text,
        flags=re.DOTALL,
    )
    return text.replace("/index.html", "/")


def target(route: str, link: str) -> tuple[str, str]:
    """Return the path and the section that a link on this route opens."""
    path, _, section = unquote(link).partition("#")
    full = normpath(join(route, path.partition("?")[0])) if path else route
    return "/" + full.strip("/"), section


def broken(pages: dict[str, str], site: Path) -> list[str]:
    """Name each link to a page or a section that does not exist."""
    names, found = {route: set(NAME.findall(page)) for route, page in pages.items()}, []
    for route, page in pages.items():
        for link in sorted({unescape(link) for link in LINK.findall(page)}):
            if ELSEWHERE.match(link):
                continue
            path, section = target(route, link)
            known = names.get(path.rstrip("/") + "/")
            if known is None and not (site / path.lstrip("/")).is_file():
                found.append(f"{route}: {link} leads to no page")
            elif known is not None and section and section not in known:
                found.append(f"{route}: {link} leads to no section")
    return found


def main() -> int:
    """Name the headings of every page, then report the links that lead nowhere."""
    site, pages = Path(sys.argv[1] if len(sys.argv) > 1 else "public"), {}
    for file in sorted(site.rglob("index.html")):
        page = tidy_page(name_headings(file.read_text(encoding="utf-8")))
        page = size_pictures(page, site)
        file.write_text(page, encoding="utf-8")
        route = f"/{file.parent.relative_to(site).as_posix()}/".replace("/./", "/")
        pages[route] = page
    for file in site.glob("sitemap*.xml"):
        file.write_text(tidy_map(file.read_text(encoding="utf-8")), encoding="utf-8")
    faults = broken(pages, site)
    print(
        "\n".join(
            [
                *faults,
                f"[links] {len(pages)} pages, {len(faults)} links inside the site lead nowhere",
            ]
        )
    )
    return 1 if faults or not pages else 0


if __name__ == "__main__":
    sys.exit(main())
