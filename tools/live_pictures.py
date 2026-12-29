"""Ask cloudcdn.pro for every picture and film of the built site, and fail when one is not online.

Use: live_pictures.py FOLDER. The site must not go live before its pictures.
"""

import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ADDRESS = re.compile(r"https://cloudcdn\.pro/[\w./%+-]+\.(?:avif|gif|jpg|mp4|png|svg|webp)\b")
READ = {".css", ".html", ".js", ".json", ".xml"}


def pictures(folder: Path) -> list[str]:
    """Every address of a picture or film in the pages, styles and scripts, once."""
    files = (path for path in folder.rglob("*") if path.suffix in READ)
    return sorted({found for path in files for found in ADDRESS.findall(path.read_text(encoding="utf-8"))})


def wait_for(error: urllib.error.HTTPError) -> int:
    """The seconds a busy server asks for: ten when it does not say, a minute at most."""
    asked = error.headers.get("Retry-After", "")
    return min(int(asked), 60) if asked.isdigit() else 10


def fault(address: str) -> str:
    """What is wrong with this address, or nothing. A busy server (429) is asked up to three times more."""
    request = urllib.request.Request(address, method="HEAD", headers={"User-Agent": "beonux-site-check"})
    for left in (3, 2, 1, 0):
        try:
            with urllib.request.urlopen(request, timeout=30) as reply:
                kind = reply.headers.get_content_maintype()
            return "" if kind in ("image", "video") else f"{address}: answers with {kind}"
        except urllib.error.HTTPError as error:
            if error.code != 429 or not left:
                return f"{address}: {error.code}"
            time.sleep(wait_for(error))
        except OSError as error:
            return f"{address}: {error}"


def main(folder: str) -> int:
    """Say what is missing. A site without any picture address was not built, so it fails too."""
    wanted = pictures(Path(folder))
    with ThreadPoolExecutor(4) as pool:
        faults = [said for said in pool.map(fault, wanted) if said]
    print(*faults, f"{len(wanted)} pictures and films, {len(faults)} not online", sep="\n")
    return int(bool(faults) or not wanted)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
