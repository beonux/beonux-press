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
        self.assertEqual(len(said), 5)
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
