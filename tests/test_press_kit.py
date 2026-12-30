# SPDX-License-Identifier: MIT
"""Unit tests for beonux-press Markdown, TeX, CLS, and rendered PDF artefacts."""

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ARTIFACTS = [
    "press-release/beonux-v0.0.1-launch",
    "press-release/beonux-v0.0.1-launch-fr",
    "fact-sheet/beonux-v0.0.1-fact-sheet",
    "reviewers-guide/beonux-v0.0.1-reviewers-guide",
    "faq/beonux-faq",
    "briefing-deck/beonux-briefing-deck",
    "briefing-deck/beonux-briefing-deck-fr",
    "brand-guidelines/trademark-and-asset-usage",
    "outreach/distro-launch-and-release-plan",
]


class TestBeonuxPressKit(unittest.TestCase):
    """The press documents have their colours, their pages and their files."""

    def test_the_latex_class_defines_the_beonux_colours_and_boxes(self) -> None:
        """The documents rely on these names."""
        cls_text = (ROOT / "tex/beonux-press.cls").read_text(encoding="utf-8")
        for token in (
            r"\ProvidesClass{beonux-press}",
            "beonuxDusk",
            "beonuxPorcelain",
            "beonuxIndigo",
            "beonuxPeriwinkle",
            r"\newcommand{\makebeonuxcover}",
            r"\newtcolorbox{beonuxrule}",
            r"\newtcolorbox{beonuximportant}",
        ):
            self.assertIn(token, cls_text)

    def test_every_document_ships_as_markdown_latex_and_pdf(self) -> None:
        """Each has its three files, and the PDF is a real one."""
        for base in ARTIFACTS:
            for ext in (".md", ".tex", ".pdf"):
                path = ROOT / f"{base}{ext}"
                self.assertTrue(path.is_file(), f"Missing artefact: {path.relative_to(ROOT)}")
            pdf = ROOT / f"{base}.pdf"
            raw = pdf.read_bytes()
            self.assertTrue(raw.startswith(b"%PDF-"), f"Invalid PDF header in {pdf}")
            self.assertGreater(len(raw), 10_000, f"Unexpectedly small PDF: {pdf}")
            if shutil.which("pdfinfo"):
                info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
                self.assertIn("Pages:", info)
                self.assertIn("Author:", info)

    def test_a_text_copy_exists_only_for_a_page_of_the_site(self) -> None:
        """A page that is taken out leaves no copy behind for search engines and assistants."""
        for folder in ("", "fr"):
            copies = {path.name for path in (ROOT / "assets/_root" / folder).glob("*.md")}
            pages = {path.name for path in (ROOT / "content" / folder).glob("*.md")}
            self.assertLessEqual(copies, pages, f"Copies without a page in {folder or 'en'}")

    def test_the_launch_plan_stays_out_of_the_site_and_the_kit(self) -> None:
        """It names whom we contact, and in which order. The owner took it out on 2026-12-29."""
        for name in ("scripts/package-media-kit.py", "assets/_root/llms-full.txt", "assets/_root/downloads.md"):
            self.assertNotIn("distro-launch", (ROOT / name).read_text(encoding="utf-8"), name)

    def test_no_latex_working_files_are_left(self) -> None:
        """A build cleans up after itself."""
        for ext in ("*.aux", "*.log", "*.out", "*.toc", "*.fls", "*.fdb_latexmk"):
            found = list(ROOT.rglob(ext))
            self.assertEqual(found, [], f"Found leftover TeX build files: {found}")

    def test_the_plain_b_marks_have_no_circle(self) -> None:
        """The black and the white mark are a plain b."""
        for name in ("beonux-symbol-white.svg", "beonux-symbol-black.svg"):
            svg = (ROOT / "assets" / name).read_text(encoding="utf-8")
            self.assertNotIn("<circle", svg)
            self.assertIn("<path", svg)

    def test_the_documents_pass_their_own_check(self) -> None:
        """The program started by itself accepts the documents here."""
        res = subprocess.run(
            ["python3", str(ROOT / "scripts/build-docs.py"), "--check"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("[build-docs] OK:", res.stdout)

    def test_the_press_site_has_its_address_and_pages_in_both_languages(self) -> None:
        """The address, the search index and the main pages, in English and French."""
        import json
        import tomllib

        cfg = tomllib.loads((ROOT / "ssg.toml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["base_url"], "https://media.beonux.com")
        self.assertEqual((ROOT / "CNAME").read_text(encoding="utf-8").strip(), "media.beonux.com")
        for locale in ("en", "fr"):
            idx = json.loads((ROOT / f"assets/search-{locale}.json").read_text(encoding="utf-8"))
            self.assertEqual(len(idx["pages"]), 10)
        for slug in ("index.md", "press-release.md", "fact-sheet.md", "brand-assets.md", "media-gallery.md", "downloads.md"):
            self.assertTrue((ROOT / "content" / slug).is_file())
            self.assertTrue((ROOT / "content/fr" / slug).is_file())


if __name__ == "__main__":
    unittest.main()
