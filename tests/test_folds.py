"""The two lists of a page: open for a reader without scripts, and still while a phone loads the page."""

import re
import unittest
from pathlib import Path

LAYOUTS = Path(__file__).resolve().parents[1] / "_layouts"


class TestFolds(unittest.TestCase):
    """Both lists come open, and only a narrow screen with scripts hides them until main.js has set them."""

    def test_both_lists_are_open_without_scripts(self) -> None:
        """Without scripts nobody could open them on a wide screen, where their title is hidden."""
        folds = re.findall(r'<details class="[^"]*\bfold"[^>]*>', (LAYOUTS / "doc.html").read_text(encoding="utf-8"))
        self.assertEqual(len(folds), 2)
        for fold in folds:
            self.assertTrue(fold.endswith(" open>"), fold)

    def test_a_narrow_screen_shows_them_closed_from_the_start(self) -> None:
        """Else everything below jumps when main.js closes them, at the width main.js uses."""
        styles, script = ((LAYOUTS / name).read_text(encoding="utf-8") for name in ("styles.css", "main.js"))
        for name, width in (("doc-toc", "80rem"), ("doc-side", "56rem")):
            self.assertIn(f"@media (max-width: {width}) {{ html:not(.no-js) .{name}.fold:not(.is-set) > :not(summary)", styles)
            self.assertIn(f'window.matchMedia("(max-width: {width})")', script)
        self.assertIn('classList.add("is-set")', script)


if __name__ == "__main__":
    unittest.main()
