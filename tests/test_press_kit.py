# SPDX-License-Identifier: MIT
"""Unit tests for beonux-press Markdown, TeX, CLS, and rendered PDF artefacts."""

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ARTIFACTS = [
    "press-release/2027-01-01-beonux-v0.0.1-launch",
    "fact-sheet/beonux-v0.0.1-fact-sheet",
    "reviewers-guide/beonux-v0.0.1-reviewers-guide",
    "faq/beonux-faq",
    "briefing-deck/beonux-briefing-deck",
    "brand-guidelines/trademark-and-asset-usage",
    "outreach/distro-launch-and-release-plan",
]


class TestBeonuxPressKit(unittest.TestCase):
    def test_cls_defines_beonux_tokens_and_macros(self) -> None:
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

    def test_all_seven_documents_ship_md_tex_and_pdf(self) -> None:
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

    def test_no_stale_latex_auxiliary_files(self) -> None:
        for ext in ("*.aux", "*.log", "*.out", "*.toc", "*.fls", "*.fdb_latexmk"):
            found = list(ROOT.rglob(ext))
            self.assertEqual(found, [], f"Found leftover TeX build files: {found}")

    def test_canonical_plain_b_marks_have_no_circle(self) -> None:
        for name in ("beonux-symbol-white.svg", "beonux-symbol-black.svg"):
            svg = (ROOT / "assets" / name).read_text(encoding="utf-8")
            self.assertNotIn("<circle", svg)
            self.assertIn("<path", svg)

    def test_build_docs_check_passes(self) -> None:
        res = subprocess.run(
            ["python3", str(ROOT / "scripts/build-docs.py"), "--check"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("[build-docs] OK:", res.stdout)


if __name__ == "__main__":
    unittest.main()
