#!/usr/bin/env python3
"""Fail unless visits in a real browser run every line of the site's own JavaScript.

Use: browser_coverage.py, after the site is built. Each visit in tests/browser/visits.js
acts on a page like a person would and checks what happens. The pages are served
from a copy that holds the readable programs, because the build shortens them.
Standard library only.
"""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from devtools import find_browser, headless_page, serve, wait_until_loaded

ROOT = Path(__file__).resolve().parents[1]
VISITS = ROOT / "tests/browser"
SOURCES = {"main.js": "_layouts/main.js", "theme-init.js": "_layouts/theme-init.js", "docs-search.js": "assets/docs-search.js"}
AT_ONCE = 4
# An ordinary page with headings, a contents list and commands to copy.
DOC = "/reviewers-guide/"
# Name of the visit, page, width, and what is different about this visitor's browser.
PLAN = [
    ("guide", DOC, 1440, "copies mac"),
    ("folds", DOC, 390, "linux"),
    ("shortcuts", DOC, 390, "mac"),
    ("header", DOC, 1440, "noplatform"),
    ("copyFails", DOC, 1440, "copies missing"),
    ("theme", DOC, 1440, ""),
    ("savedTheme", DOC, 1440, "saved"),
    ("noStorage", DOC, 1440, "nostorage"),
    ("language", DOC, 1440, ""),
    ("search", DOC, 1440, "slow"),
    ("searchFails", DOC, 1440, "offline"),
    ("front", "/", 1440, ""),
    ("commands", "/downloads/", 1440, "copies"),
    ("opening", "/", 1440, "motion player"),
    ("noFilm", "/", 1440, "motion refuseplay"),
    ("still", "/", 1440, ""),
    ("tabs", "/bare.html", 1440, "copies"),
    ("noCopies", "/bare.html", 1440, "nocopies"),
    ("answers", "/bare.html", 1440, ""),
    ("bare", "/bare.html", 390, "noobserver"),
    ("empty", "/empty.html", 390, ""),
]
PRELUDES = {
    "refuseplay": "HTMLMediaElement.prototype.play = () => { window.refused = true; return Promise.reject(new Error('refused')); };",
    "copies": "Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => { window.copied = text; }}});",
    "nocopies": "Object.defineProperty(navigator, 'clipboard', {value: undefined});",
    "missing": "window.fetch = async () => ({ok: false, status: 404});",
    "mac": "Object.defineProperty(navigator, 'platform', {value: 'MacIntel'});",
    "linux": "Object.defineProperty(navigator, 'platform', {value: 'Linux x86_64'});",
    "noplatform": "Object.defineProperty(navigator, 'platform', {value: ''});",
    # The opening has two films, one on each screen: "playing" is true while one of them plays.
    "player": "const films = new Set(); Object.defineProperty(window, 'playing', {get: () => films.size > 0});"
    " HTMLMediaElement.prototype.play = async function () { films.add(this); };"
    " HTMLMediaElement.prototype.pause = function () { films.delete(this); };"
    " Object.defineProperty(HTMLMediaElement.prototype, 'paused', {get() { return !films.has(this); }});",
    "saved": "localStorage.setItem('docs-theme', 'dark');",
    "nostorage": "Object.defineProperty(window, 'localStorage', {get() { throw new Error('blocked'); }});",
    "slow": "const get = window.fetch; window.fetch = async (...all) => { await new Promise(done => setTimeout(done, 400)); return get(...all); };",
    "offline": "window.fetch = async () => { throw new Error('offline'); };",
    "noobserver": "delete window.IntersectionObserver;",
}


def readable_copy(public: Path, copy: Path) -> None:
    """Copy the built site, with each shortened program replaced by its source."""
    shutil.copytree(public, copy, dirs_exist_ok=True)
    for name, source in SOURCES.items():
        for built in copy.rglob(f"{name.removesuffix('.js')}.*js"):
            shutil.copyfile(ROOT / source, built)
    for page in copy.rglob("*.html"):
        text = re.sub(r' integrity="[^"]*"', "", page.read_text(encoding="utf-8"))
        # The other language is named by its full address, which here is this server.
        page.write_text(re.sub(r'(hreflang="[^"]*" href=")https://[a-z]+\.beonux\.com', r"\1", text), encoding="utf-8")
    for page in [*VISITS.glob("*.html"), *VISITS.glob("*.json")]:
        shutil.copyfile(page, copy / page.name)
    for name, source in SOURCES.items():
        shutil.copyfile(ROOT / source, copy / name)


def source_of(url: str) -> str | None:
    """Name the program behind an address such as /main.2b37cb6f.js."""
    name = re.sub(r"\.[0-9a-f]{8}\.js$", ".js", url.rsplit("/", 1)[-1])
    return name if name in SOURCES else None


def ran(functions: list[dict], length: int) -> bytearray:
    """Mark each character that ran. A range inside another one overrides it."""
    marks = bytearray(length)
    for function in functions:
        for block in function["ranges"]:
            start, end = block["startOffset"], min(block["endOffset"], length)
            marks[start:end] = (b"\1" if block["count"] else b"\0") * (end - start)
    return marks


def missed_lines(source: str, marks: bytearray) -> tuple[list[int], int]:
    """List the lines with code that did not run, and count the lines with code."""
    blank = lambda match: re.sub(r"\S", " ", match[0])
    code = re.sub(r"/\*.*?\*/|^\s*//[^\n]*", blank, source, flags=re.DOTALL | re.MULTILINE)
    missed, total, at = [], 0, 0
    for number, line in enumerate(code.splitlines(keepends=True), 1):
        words = [at + match.start() for match in re.finditer(r"\w", line)]
        total += bool(words)
        if any(not marks[place] for place in words):
            missed.append(number)
        at += len(line)
    return missed, total


def visit(cdp, origin: str, name: str, page: str, width: int, traits: str) -> list[dict]:
    """Make one visit, and return what the browser counted during it."""
    cdp.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": 900, "deviceScaleFactor": 1, "mobile": False})
    motion = "no-preference" if "motion" in traits.split() else "reduce"
    cdp.call(
        "Emulation.setEmulatedMedia",
        {"features": [{"name": "prefers-reduced-motion", "value": motion}, {"name": "prefers-color-scheme", "value": "light"}]},
    )
    prelude = "".join(PRELUDES[trait] for trait in traits.split() if trait in PRELUDES)
    added = cdp.call("Page.addScriptToEvaluateOnNewDocument", {"source": f"{{{prelude}}}"})
    cdp.call("Page.navigate", {"url": origin + page})
    wait_until_loaded(cdp, origin + page)
    cdp.call("Runtime.evaluate", {"expression": (VISITS / "visits.js").read_text(encoding="utf-8")})
    if name == "folds":
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False})
    if name == "theme":
        cdp.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-color-scheme", "value": "dark"}]})
    seen = cdp.call(
        "Runtime.evaluate",
        {"expression": f"visits.{name}().then(() => '', fault => fault.message)", "awaitPromise": True, "returnByValue": True},
    )
    fault = seen["result"].get("value", seen["result"].get("description"))
    if fault:
        raise RuntimeError(f"visit {name} on {page}: {fault}")
    counted = cdp.call("Profiler.takePreciseCoverage")["result"]
    cdp.call("Page.removeScriptToEvaluateOnNewDocument", {"identifier": added["identifier"]})
    cdp.call("Runtime.evaluate", {"expression": "try { localStorage.clear(); } catch {}"})
    return counted


def watch(browser: str, origin: str, step: tuple) -> list[dict]:
    """Make one visit in a browser of its own: headless Chrome 159 on macOS stops by itself after 31 seconds."""
    with headless_page(browser) as cdp:
        cdp.call("Emulation.setFocusEmulationEnabled", {"enabled": True})  # a hidden page is never told about the keyboard
        cdp.call("Profiler.enable")
        cdp.call("Profiler.startPreciseCoverage", {"callCount": True, "detailed": True})
        return visit(cdp, origin, *step)


def measure(browser: str, site: Path) -> dict[str, bytearray]:
    """Make every visit, and join what ran in each program."""
    marks = {name: bytearray(len((ROOT / path).read_text(encoding="utf-8"))) for name, path in SOURCES.items()}
    with serve(site) as origin, ThreadPoolExecutor(AT_ONCE) as pool:
        for scripts in pool.map(lambda step: watch(browser, origin, step), PLAN):
            for script in scripts:
                if name := source_of(script["url"]):
                    new = ran(script["functions"], len(marks[name]))
                    marks[name] = bytearray(a | b for a, b in zip(marks[name], new))
    return marks


def main() -> int:
    """Measure the built site and name each line that no visit runs."""
    browser = find_browser()
    if not browser:
        print("[browser coverage] FAIL: no Chrome found")
        return 1
    with tempfile.TemporaryDirectory() as folder:
        readable_copy(ROOT / "public", Path(folder))
        marks = measure(browser, Path(folder))
    failed = False
    for name, path in SOURCES.items():
        missed, total = missed_lines((ROOT / path).read_text(encoding="utf-8"), marks[name])
        failed |= bool(missed)
        print(f"[browser coverage] {path}: {total - len(missed)}/{total} lines" + (f", never run: {missed}" if missed else ""))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
