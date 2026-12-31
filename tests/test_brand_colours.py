# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Check that every page names the brand colours that the website really uses."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("content/brand-assets.md", "content/fr/brand-assets.md", "brand-guidelines/trademark-and-asset-usage.md")
# The name of a brand colour, and the token of styles/1-foundation.css that holds it in the light or the dark theme.
TOKENS = {"Dusk": ("dark", "--bg"), "Porcelain": ("light", "--bg"), "Periwinkle": ("dark", "--accent"), "Indigo": ("light", "--accent")}


def tokens():
    """The tokens of both themes; the light one comes first in the file."""
    text = (ROOT / "styles/1-foundation.css").read_text(encoding="utf-8")
    light, dark = re.findall(r"\{([^{}]*--accent:[^{}]*)\}", text)[:2]
    return {name: dict(re.findall(r"(--[\w-]+):\s*(#\w{6})\b", block)) for name, block in (("light", light), ("dark", dark))}


class TestBrandColours(unittest.TestCase):
    """The tables for designers, against the style of the pages and the class of the documents."""

    def test_each_table_names_the_colours_of_the_pages(self):
        """A designer copies them from there, in either language."""
        themes = tokens()
        for page in PAGES:
            table = dict(re.findall(r"^\| \**(\w+)\** \| `(#\w{6})` \|", (ROOT / page).read_text(encoding="utf-8"), re.MULTILINE))
            for name, (theme, token) in TOKENS.items():
                with self.subTest(page=page, name=name):
                    self.assertEqual(table.get(name, table.get("Porcelaine")).lower(), themes[theme][token].lower())

    def test_the_documents_draw_the_same_colours(self):
        """The class of the PDF files has names for them too."""
        drawn = dict(
            re.findall(r"\\definecolor\{beonux(\w+)\}\{HTML\}\{(\w{6})\}", (ROOT / "tex/beonux-press.cls").read_text(encoding="utf-8"))
        )
        for name, (theme, token) in TOKENS.items():
            with self.subTest(name=name):
                self.assertEqual(f"#{drawn[name]}".lower(), tokens()[theme][token].lower())


if __name__ == "__main__":
    unittest.main()
