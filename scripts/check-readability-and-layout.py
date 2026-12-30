#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Measure reading ease (EN & FR) and real-browser layout/structure across every built page.

Standard library only (Python 3.11+) plus any local Chromium/Chrome binary for
real headless phone (390x844), desktop (1440x900), and no-JS verification.

Usage:
    python3 scripts/check-readability-and-layout.py [--public public] [--baseline docs/QUALITY-BASELINE.md] [--no-fail]
"""

from __future__ import annotations

import argparse
import re
import time
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

from devtools import CDPClient, find_browser, headless_page, serve, wait_until_loaded

ROOT = Path(__file__).resolve().parent.parent
ROUTE_BATCH, AT_ONCE = 3, 4
BASE, STYLES = "_layouts/base.html", "_layouts/styles.css"
PHONE_HEIGHT = 844

# ---------------------------------------------------------------------------
# Syllable counters & Reading Ease formulas (English Flesch & French Kandel-Moles)
# ---------------------------------------------------------------------------

EN_VOWELS = "aeiouy"
FR_VOWELS = "aeiouyàâäéèêëîïôöùûüœæ"

EN_PASSIVE_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being)\s+(?:[a-z]+ly\s+)?(?:[a-z]{3,}(?:ed|en)|built|made|kept|set|put|run|sent|done|seen|shown|written|given|taken|found|stored|used|served|loaded|mounted|verified|installed|configured)\b",
    re.I,
)
FR_PASSIVE_RE = re.compile(
    r"\b(?:est|sont|était|étaient|sera|seront|soit|soient|été)\s+(?:[a-zàâäéèêëîïôöùûüœæç]{3,}(?:é|ée|és|ées|it|ite|its|ites|is|ise|ises|u|ue|us|ues))\b",
    re.I,
)


def count_syllables_en(word: str) -> int:
    """Function `count_syllables_en`."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def count_syllables_fr(word: str) -> int:
    """Function `count_syllables_fr`."""
    w = re.sub(r"[^a-zàâäéèêëîïôöùûüœæ]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    # Mute trailing -e / -es / -ent (rough French orthographic rule)
    if len(w) > 4 and w.endswith("ent"):
        w = w[:-3]
    elif len(w) > 3 and w.endswith("es"):
        w = w[:-2]
    elif len(w) > 2 and w.endswith("e"):
        w = w[:-1]
    groups = re.findall(f"[{FR_VOWELS}]+", w)
    return max(1, len(groups))


def split_sentences(text: str) -> list[str]:
    """Function `split_sentences`."""
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    # Protect common decimals/versions like 0.0.1 or 3.0 or 127.0.0.1
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", clean)
    protected = re.sub(r"([a-z])\.([a-z])", r"\1<DOT>\2", protected, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+", protected)
    out = []
    for p in parts:
        s = p.replace("<DOT>", ".").strip()
        if re.search(r"[A-Za-zÀ-ÿ0-9]", s):
            out.append(s)
    return out


def extract_words(text: str) -> list[str]:
    # Strip inline code-like tokens with slashes/dots only when scoring prose words
    """Function `extract_words`."""
    return re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:[-'’][A-Za-zÀ-ÿ0-9]+)*", text)


def reading_ease(sentences: list[str], lang: str) -> tuple[float, float, int, float]:
    """Function `reading_ease`."""
    words: list[str] = []
    max_len = 0
    passive_sents = 0
    passive_re = FR_PASSIVE_RE if lang == "fr" else EN_PASSIVE_RE

    for s in sentences:
        ws = extract_words(s)
        if not ws:
            continue
        words.extend(ws)
        if len(ws) > max_len:
            max_len = len(ws)
        if passive_re.search(s):
            passive_sents += 1

    if not sentences or not words:
        return 100.0, 0.0, 0, 0.0

    asl = len(words) / len(sentences)
    syll_fn = count_syllables_fr if lang == "fr" else count_syllables_en
    total_syll = sum(syll_fn(w) for w in words)
    asw = total_syll / len(words)

    if lang == "fr":
        # Kandel & Moles French Reading Ease
        score = 207.0 - 1.015 * asl - 73.6 * asw
    else:
        # Flesch Reading Ease (English)
        score = 206.835 - 1.015 * asl - 84.6 * asw

    passive_ratio = (passive_sents / len(sentences)) * 100.0
    return round(score, 1), round(asl, 1), max_len, round(passive_ratio, 1)


# ---------------------------------------------------------------------------
# HTML Text & Structure Extractor (for built public/ pages)
# ---------------------------------------------------------------------------

# Tags that never have an end tag, so they must not count as a part that is open.
VOID_TAGS = frozenset("area base br col embed hr img input link meta source track wbr".split())
# Code, menus, lists of pages, buttons and lines that are no prose.
SKIPPED_TAGS = frozenset("pre code nav script style table svg button kbd".split())
SKIPPED_CLASSES = frozenset("doc-side doc-toc doc-actions doc-foot pager related term doc-kind eyebrow hero-meta hero-actions "
                            "find-answer-note".split())


class PageTextExtractor(HTMLParser):
    """Class `PageTextExtractor`."""
    def __init__(self) -> None:
        super().__init__()
        self.lang = "en"
        self.in_main = False
        self.main_count = 0
        self.h1_count = 0
        self.skip_depth = 0
        self.in_p = False
        self.in_heading = False
        self.p_class = ""
        self.buf: list[str] = []
        self.paragraphs: list[tuple[str, str]] = []
        self.headings: list[str] = []
        self.layout_hint = "_layouts/doc.html"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Track the page language, the main landmark and the prose inside it."""
        attr = dict(attrs)
        if tag == "html" and attr.get("lang"):
            self.lang = "fr" if attr["lang"].lower().startswith("fr") else "en"
        if tag == "main":
            self.in_main = True
            self.main_count += 1
        elif self.in_main and tag not in VOID_TAGS:
            self._open_element(tag, attr.get("class") or "")

    def _open_element(self, tag: str, cls: str) -> None:
        """Start a paragraph or heading, or skip an element that holds no prose."""
        classes = cls.split()
        self._hint_layout(cls, classes)
        if tag == "h1":
            self.h1_count += 1
        if self.skip_depth > 0 or tag in SKIPPED_TAGS or SKIPPED_CLASSES.intersection(classes):
            self.skip_depth += 1
        elif tag == "p":
            self.in_p = True
            self.p_class = cls
            self.buf = []
        elif tag in {"h1", "h2", "h3"}:
            self.in_heading = True
            self.buf = []

    def _hint_layout(self, cls: str, classes: list[str]) -> None:
        """Name the template to blame when a structural check fails."""
        if "hero" in classes:
            self.layout_hint = "_layouts/index.html"
        elif "error-code" in cls or "page-404" in cls:
            self.layout_hint = "_layouts/404.html"

    def handle_endtag(self, tag: str) -> None:
        """Function `handle_endtag`."""
        if tag == "main":
            self.in_main = False
            return
        if not self.in_main or tag in VOID_TAGS:
            return
        if self.skip_depth > 0:
            self.skip_depth -= 1
            return
        if tag == "p" and self.in_p:
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.paragraphs.append((self.p_class, text))
            self.in_p = False
            self.buf = []
        elif tag in {"h1", "h2", "h3"} and self.in_heading:
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.headings.append(text)
            self.in_heading = False
            self.buf = []

    def handle_data(self, data: str) -> None:
        """Function `handle_data`."""
        if self.in_main and self.skip_depth == 0 and (self.in_p or self.in_heading):
            self.buf.append(data)


BROWSER_AUDIT_JS = r"""
(() => {
  const mains = document.querySelectorAll('main');
  const h1s = document.querySelectorAll('h1');
  const h1 = h1s[0] || null;
  const lead = document.querySelector('.hero-lead, .doc-lead, .prose > p, main > p');
  const prose = document.querySelector('.prose, .hero');
  const bodyStyle = getComputedStyle(document.body);
  const bodyFont = parseFloat(bodyStyle.fontSize) || 0;
  const bodyLh = parseFloat(bodyStyle.lineHeight) || 0;
  const h1Rect = h1 ? h1.getBoundingClientRect() : null;
  const leadRect = lead ? lead.getBoundingClientRect() : null;
  const proseRect = prose ? prose.getBoundingClientRect() : null;

  const secondarySelectors = '.related, .carousel, .logo-wall, .newsletter';
  const secondaries = Array.from(document.querySelectorAll(secondarySelectors));
  let secondaryBeforeMainCopy = false;
  if (proseRect) {
    for (const el of secondaries) {
      const r = el.getBoundingClientRect();
      if (r.height > 0 && r.top < proseRect.bottom - 2) {
        secondaryBeforeMainCopy = true;
      }
    }
  }

  const mainTextLen = mains[0] ? (mains[0].innerText || '').trim().length : 0;
  const h1Visible = h1 ? (getComputedStyle(h1).display !== 'none' && getComputedStyle(h1).visibility !== 'hidden' && parseFloat(getComputedStyle(h1).opacity) > 0) : false;
  const leadVisible = lead ? (getComputedStyle(lead).display !== 'none' && getComputedStyle(lead).visibility !== 'hidden' && parseFloat(getComputedStyle(lead).opacity) > 0) : false;

  return {
    mainCount: mains.length,
    h1Count: h1s.length,
    bodyFontPx: Math.round(bodyFont * 100) / 100,
    lineHeightRatio: bodyFont > 0 ? Math.round((bodyLh / bodyFont) * 100) / 100 : 0,
    h1Top: h1Rect ? Math.round(h1Rect.top) : -1,
    h1Bottom: h1Rect ? Math.round(h1Rect.bottom) : -1,
    leadTop: leadRect ? Math.round(leadRect.top) : -1,
    leadBottom: leadRect ? Math.round(leadRect.bottom) : -1,
    secondaryBeforeMainCopy,
    mainTextLen,
    h1Visible,
    leadVisible,
  };
})()
"""


def inspect(cdp: CDPClient, url: str, width: int, height: int, js_enabled: bool) -> dict:
    """Show a page one way, and measure it."""
    cdp.call(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 600},
    )
    cdp.call("Emulation.setScriptExecutionDisabled", {"value": not js_enabled})
    cdp.call("Page.navigate", {"url": url})
    wait_until_loaded(cdp, url)
    time.sleep(0.22)
    # Runtime.evaluate works even when page script execution is disabled.
    res = cdp.call("Runtime.evaluate", {"expression": BROWSER_AUDIT_JS, "returnByValue": True})
    return res["result"]["value"]


def run_browser_checks(public_dir: Path, routes: list[str]) -> dict[str, dict]:
    """Measure every page on a phone, on a phone without scripts and on a desktop."""
    browser = find_browser()
    if not browser:
        raise SystemExit("[layout] FAIL: no Chrome found, so no page was laid out")

    def measure(batch: list[str]) -> dict[str, dict]:
        """Measure a few pages in a browser of their own: headless Chrome 159 on macOS stops after 31 seconds."""
        with headless_page(browser) as cdp:
            return {route: {
                "mobile": inspect(cdp, origin + route, 390, 844, True),
                "mobile_nojs": inspect(cdp, origin + route, 390, 844, False),
                "desktop": inspect(cdp, origin + route, 1440, 900, True),
            } for route in batch}

    batches = [routes[start:start + ROUTE_BATCH] for start in range(0, len(routes), ROUTE_BATCH)]
    with serve(public_dir) as origin, ThreadPoolExecutor(AT_ONCE) as pool:
        return {route: seen for found in pool.map(measure, batches) for route, seen in found.items()}


def discover_html_pages(public_dir: Path) -> list[tuple[str, Path]]:
    """Function `discover_html_pages`."""
    pages: list[tuple[str, Path]] = []
    for path in sorted(public_dir.rglob("index.html")):
        rel = path.relative_to(public_dir)
        if rel.parts and rel.parts[0].startswith("."):
            continue
        if len(rel.parts) == 1:
            route = "/"
        else:
            route = "/" + "/".join(rel.parts[:-1]) + "/"
        pages.append((route, path))
    return pages


def measure_copy(parser: PageTextExtractor) -> dict:
    """Score the prose of one page."""
    paragraphs = [split_sentences(text) for _cls, text in parser.paragraphs]
    sentences = [sentence for paragraph in paragraphs for sentence in paragraph]
    counted = [(len(extract_words(sentence)), sentence) for sentence in sentences]
    score, average, longest, passive = reading_ease(sentences, parser.lang)
    return {
        "reading_ease": score,
        "avg_sentence": average,
        "max_sentence": longest,
        "max_para_sents": max(map(len, paragraphs), default=0),
        "opening_words": len(extract_words(parser.paragraphs[0][1])) if parser.paragraphs else 0,
        "passive_pct": passive,
        "long_sents": [(words, sentence) for words, sentence in counted if words >= 20],
    }


def copy_failures(copy: dict, lang: str) -> list[tuple[str, str]]:
    """Compare the prose scores with the writing budget."""
    checks = (
        (copy["reading_ease"] < 60.0, f"reading-ease {copy['reading_ease']} < 60 ({lang.upper()})"),
        (copy["max_sentence"] >= 20, f"max-sentence {copy['max_sentence']}w >= 20w ({len(copy['long_sents'])} long)"),
        (copy["max_para_sents"] > 4, f"paragraph {copy['max_para_sents']} sents > 4"),
        (not 1 <= copy["opening_words"] <= 50, f"opening-answer {copy['opening_words']}w (must be 1..50w)"),
        (copy["passive_pct"] > 15.0, f"passive-voice {copy['passive_pct']}% > 15%"),
    )
    return [(message, f"content ({lang})") for failed, message in checks if failed]


def structure_failures(parser: PageTextExtractor) -> list[tuple[str, str]]:
    """Require one main landmark and one main heading in the static HTML."""
    checks = (
        (parser.main_count != 1, f"main-count={parser.main_count}", BASE),
        (parser.h1_count != 1, f"h1-count={parser.h1_count}", parser.layout_hint),
    )
    return [(message, source) for failed, message, source in checks if failed]


def view_failures(mode: str, m: dict, layout: str) -> list[tuple[str, str]]:
    """Check the measurements shared by every viewport."""
    unreadable = not m.get("h1Visible") or not m.get("leadVisible") or m.get("mainTextLen", 0) < 40
    checks = (
        (m.get("mainCount") != 1, f"main={m.get('mainCount')}", BASE),
        (m.get("h1Count") != 1, f"h1={m.get('h1Count')}", layout),
        (m.get("bodyFontPx", 0) < 16.0, f"font={m.get('bodyFontPx')}px < 16px", STYLES),
        (m.get("lineHeightRatio", 0) < 1.45, f"lh={m.get('lineHeightRatio')} < 1.45", STYLES),
        (m.get("secondaryBeforeMainCopy"), "secondary-before-copy", layout),
        (unreadable, "unreadable", layout),
    )
    return [(f"{mode}: {message}", source) for failed, message, source in checks if failed]


def fold_failures(mode: str, m: dict, layout: str) -> list[tuple[str, str]]:
    """Require the title and lead inside the first phone screen."""
    return [
        (f"{mode}: {name}-below-fold (y={m.get(name + 'Top')}..{m.get(name + 'Bottom')})", layout)
        for name in ("h1", "lead")
        if m.get(name + "Top", -1) < 0 or m.get(name + "Bottom", 9999) > PHONE_HEIGHT
    ]


def browser_failures(views: dict, layout: str) -> list[tuple[str, str]]:
    """Check each measured viewport of one page."""
    failures: list[tuple[str, str]] = []
    for mode in ("mobile", "mobile_nojs", "desktop") if views else ():
        failures += view_failures(mode, views[mode], layout)
        if mode != "desktop":
            failures += fold_failures(mode, views[mode], layout)
    return failures


def audit_page(route: str, path: Path, views: dict) -> dict:
    """Combine the prose, structure and browser findings for one page."""
    parser = PageTextExtractor()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    if route.endswith("/404/"):
        parser.layout_hint = "_layouts/404.html"
    copy = measure_copy(parser)
    findings = (copy_failures(copy, parser.lang) + structure_failures(parser)
                + browser_failures(views, parser.layout_hint))
    return {
        "route": route,
        "lang": parser.lang,
        "layout": parser.layout_hint,
        **copy,
        "long_sents": copy["long_sents"][:3],
        "browser": views,
        "failures": [message for message, _source in findings],
        "responsible": sorted({source for _message, source in findings}),
    }


def audit_pages(public_dir: Path) -> list[dict]:
    """Audit every built page."""
    pages = discover_html_pages(public_dir)
    browser_data = run_browser_checks(public_dir, [route for route, _path in pages])
    return [audit_page(route, path, browser_data.get(route) or {}) for route, path in pages]


def pixel_coordinate(metrics: dict, name: str) -> str:
    """Format only a measured integer coordinate for release reports."""
    value = metrics.get(name)
    if type(value) is not int:
        return "n/a"
    return str(int(value))


def write_baseline_markdown(rows: list[dict], out_path: Path) -> None:
    """Function `write_baseline_markdown`."""
    failing = [r for r in rows if r["failures"]]
    lines = [
        "# Beonux Wiki · Readability & Layout Baseline",
        "",
        f"Measured **{len(rows)}** built pages ({sum(1 for r in rows if r['lang']=='en')} EN, {sum(1 for r in rows if r['lang']=='fr')} FR). "
        f"Failing pages: **{len(failing)}**.",
        "",
        "| Route | Lang | Ease (≥60) | Max Sent (<20) | Max Para (≤4) | Open (≤50w) | Passive (≤15%) | Phone H1/Lead Fold | Status | Responsible |",
        "| :--- | :---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        b = r["browser"].get("mobile_nojs") or r["browser"].get("mobile") or {}
        fold = f"y={pixel_coordinate(b, 'h1Top')}..{pixel_coordinate(b, 'leadBottom')}" if b else "n/a"
        status = "PASS" if not r["failures"] else "FAIL"
        resp = ", ".join(r["responsible"]) if r["responsible"] else "—"
        lines.append(
            f"| `{r['route']}` | {r['lang'].upper()} | {r['reading_ease']} | {r['max_sentence']}w | "
            f"{r['max_para_sents']} | {r['opening_words']}w | {r['passive_pct']}% | {fold} | **{status}** | {resp} |"
        )
    if failing:
        lines += ["", "## Failing Pages Detail", ""]
        for r in failing:
            lines.append(f"- **`{r['route']}`** (`{r['layout']}`): " + "; ".join(r["failures"]))
            for wc, s in r["long_sents"]:
                lines.append(f"  - Long sentence ({wc}w): _{s}_")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    """Function `main`."""
    parser = argparse.ArgumentParser(description="Check Beonux Wiki EN/FR reading ease & browser layout.")
    parser.add_argument("--public", default="public", help="Built HTML directory")
    parser.add_argument("--baseline", help="Write Markdown baseline report to this path")
    parser.add_argument("--no-fail", action="store_true", help="Exit 0 even when failures are found (for baseline capture)")
    args = parser.parse_args()

    public_dir = (ROOT / args.public).resolve()
    if not public_dir.is_dir():
        raise SystemExit(f"Built site directory not found: {public_dir}")

    rows = audit_pages(public_dir)
    failing = [r for r in rows if r["failures"]]

    if args.baseline:
        write_baseline_markdown(rows, ROOT / args.baseline)

    for r in rows:
        b = r["browser"].get("mobile_nojs") or {}
        tag = "PASS" if not r["failures"] else "FAIL"
        print(
            f"[{tag}] {r['route']:<20} ({r['lang'].upper()}) ease={r['reading_ease']:<5} "
            f"max_sent={r['max_sentence']:<2}w para={r['max_para_sents']} open={r['opening_words']:<2}w "
            f"passive={r['passive_pct']:<4}% mobile_nojs_lead_y={pixel_coordinate(b, 'leadBottom')}"
        )
        if r["failures"]:
            print(f"       -> {'; '.join(r['failures'])}  [responsible: {', '.join(r['responsible'])}]")

    print(f"\nSummary: {len(rows) - len(failing)}/{len(rows)} pages passed, {len(failing)} failing.")
    if failing and not args.no_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
