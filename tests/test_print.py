"""Keep printed pages on A4, in the golden ratio, without the parts that only work on a screen."""

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "_layouts/styles.css").read_text(encoding="utf-8")
SHEET = (210, 297)


class TestPaper(unittest.TestCase):
    """The sheet, its margins and what stays off it."""

    def test_text_and_margins_follow_the_golden_ratio(self) -> None:
        """Text block and margins follow the golden ratio on an A4 sheet."""
        found = re.search(r"@page \{\s*size: A4 portrait;\s*margin: ([\d.]+)mm ([\d.]+)mm ([\d.]+)mm;", CSS)
        self.assertIsNotNone(found)
        top, side, bottom = map(float, found.groups())
        width, height = SHEET[0] - 2 * side, SHEET[1] - top - bottom
        self.assertAlmostEqual(height / width, 1.618, places=2)
        self.assertAlmostEqual(bottom / top, 1.618, delta=0.01)

    def test_screen_parts_stay_off_the_paper(self) -> None:
        """Menus, buttons, forms and demonstrations are not printed."""
        hidden = re.search(r":is\(#paper,(.*?)\) \{ display: none !important; \}", CSS, re.DOTALL)
        self.assertIsNotNone(hidden)
        names = {name.strip() for name in hidden.group(1).split(",")}
        self.assertLessEqual({".masthead", ".site-footer", ".doc-actions", ".btn", "main form", "main button"}, names)

    def test_nothing_is_cut(self) -> None:
        """Rows, figures and commands stay whole, and a title never ends a page."""
        for rule in (r"tr, figure[^}]*break-inside: avoid", r"h1, h2, h3, h4, caption[^}]*break-after: avoid", r"orphans: 3; widows: 3"):
            with self.subTest(rule=rule):
                self.assertRegex(CSS, rule)


def light(colour: str) -> float:
    """Return the relative luminance of a colour, as WCAG 2.2 defines it."""
    parts = [int(colour[at : at + 2], 16) / 255 for at in (0, 2, 4)]
    red, green, blue = (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, two: str) -> float:
    """Return the contrast of two colours."""
    low, high = sorted((light(one), light(two)))
    return (high + 0.05) / (low + 0.05)


class TestInk(unittest.TestCase):
    """Small text on paper has a contrast of 7 to 1 or more."""

    def test_every_ink_of_the_documents_reaches_seven_to_one(self) -> None:
        """Each colour of text is measured on each ground that it stands on."""
        source = (ROOT / "tex/beonux-press.cls").read_text(encoding="utf-8")
        colours = dict(re.findall(r"definecolor\{beonux(\w+)\}\{HTML\}\{(\w{6})\}", source))
        grounds = {
            "Ink": ("Porcelain", "Surface"),
            "Body": ("RuleBg", "WarnBg"),
            "Slate": ("Porcelain", "Surface"),
            "Indigo": ("Porcelain", "Surface"),
            "RuleInk": ("RuleBg",),
            "WarnInk": ("WarnBg",),
            "CoverSub": ("Dusk",),
            "CoverFoot": ("Dusk",),
            "Periwinkle": ("Dusk",),
        }
        for ink, places in grounds.items():
            for place in places:
                with self.subTest(ink=ink, place=place):
                    self.assertGreaterEqual(contrast(colours[ink], colours[place]), 7)
        for pill in ("BadgeDark", "Indigo"):
            with self.subTest(pill=pill):
                self.assertGreaterEqual(contrast("FFFFFF", colours[pill]), 7)

    def test_every_ink_of_a_printed_page_reaches_seven_to_one(self) -> None:
        """The printed page is white. The lines between rows are no text."""
        paper = re.search(r"/\* print:start(.*)", CSS, re.DOTALL).group(1)
        for colour in set(re.findall(r"[ {]color: #([0-9a-f]{6}|[0-9a-f]{3})\b", paper)):
            whole = colour if len(colour) == 6 else "".join(2 * digit for digit in colour)
            with self.subTest(colour=colour):
                self.assertGreaterEqual(contrast(whole, "ffffff"), 7)


class TestDocuments(unittest.TestCase):
    """The PDF documents and what the pages say of them."""

    @unittest.skipUnless(shutil.which("pdfinfo"), "pdfinfo is not here")
    def test_each_document_is_a4_with_the_pages_its_web_page_names(self) -> None:
        """Every document is A4, and has the pages its web page names."""
        said = {}
        for page in (ROOT / "content").rglob("*.md"):
            for name, count in re.findall(
                r"/downloads/files/([\w.-]+\.pdf)\) \(A4[^,)]*, (\d+) pages?\)", page.read_text(encoding="utf-8")
            ):
                said.setdefault(name, set()).add(int(count))
        self.assertEqual(len(said), 6)
        for path in ROOT.glob("*/*.pdf"):
            info = subprocess.check_output(["pdfinfo", str(path)], text=True)
            with self.subTest(document=path.name):
                self.assertIn("(A4)", info)
                if path.parent.name == "outreach":  # The launch plan is for us, so no page names it.
                    continue
                self.assertIn({int(re.search(r"Pages:\s+(\d+)", info).group(1))}, (said.get(path.name), {1}))

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext is not here")
    def test_words_can_be_copied(self) -> None:
        """Hyphens, brackets and minus signs stay when somebody copies the text, as in ROYAUME-UNI or (Dusk."""
        for path in ROOT.glob("*/*.pdf"):
            source = re.sub(r"\]\([^)]*\)|<[^>]*>|https?://\S+|[`*]", " ", path.with_suffix(".md").read_text(encoding="utf-8"))
            wanted = set(re.findall(r"(?<![\w/.-])(?:\w+(?:-\w+)+|[(\u2212]\w+)", source))
            text = re.sub(r"\s", "", subprocess.check_output(["pdftotext", str(path), "-"], text=True))
            with self.subTest(document=path.name):
                self.assertEqual({word for word in wanted if word not in text}, set())


if __name__ == "__main__":
    unittest.main()
