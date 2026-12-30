"""Keep first visits on the small font files: the full ones weigh ten times as much."""

import html
import re
import types
import unittest
from unittest import mock

from support import ROOT, load

FONTS = ROOT / "assets/_root/fonts"
CSS = (ROOT / "_layouts/styles.css").read_text(encoding="utf-8")
FACE = re.compile(r"@font-face\s*\{[^}]*?-latin\.woff2[^}]*?unicode-range:\s*([^;]+);")


def covered(ranges):
    """The letters that a CSS unicode-range names."""
    points = set()
    for part in ranges.split(","):
        first, _, last = part.strip().removeprefix("U+").partition("-")
        points.update(range(int(first, 16), int(last or first, 16) + 1))
    return points


def words(page):
    """What a reader sees: no scripts, styles or tags."""
    page = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.DOTALL)
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


class FakeFont(dict):
    """A font that remembers what is done to it."""

    opened = []

    def __init__(self, path, recalcTimestamp):
        """Every font but the terminal cut has weights to choose from."""
        super().__init__({} if "mono" in path.name else {"fvar": 1})
        self.path, self.saved, self.letters, self.weights = path, None, (), None
        FakeFont.opened.append(self)

    def save(self, path):
        """Remember where."""
        self.saved = path


class FakeSubsetter:
    """Hands the chosen letters to the font."""

    def __init__(self, options):
        """Keep the options."""
        self.features = options.layout_features

    def populate(self, unicodes):
        """Keep the letters."""
        self.letters = unicodes

    def subset(self, font):
        """Tell the font."""
        font.letters, font.features = set(self.letters), self.features


def weigh(font, axes):
    """Choose the weights."""
    font.weights = axes["wght"]
    return font


class TestFonts(unittest.TestCase):
    """The small files hold everything the pages write."""

    def test_every_character_is_in_the_small_fonts(self):
        """One missing arrow makes the browser fetch a 350 KB font."""
        faces = FACE.findall(CSS)
        self.assertEqual(len(faces), 5)
        small, pages = set.intersection(*map(covered, faces)), sorted((ROOT / "public").rglob("*.html"))
        self.assertTrue(pages, "build the site first")
        for page in pages:
            with self.subTest(page=str(page.relative_to(ROOT))):
                self.assertEqual({c for c in words(page.read_text(encoding="utf-8")) if ord(c) not in small}, set())

    def test_the_small_fonts_stay_small_and_have_every_weight(self):
        """Unused weights nearly double these files; a weight they lack would look wrong."""
        sizes = {path.name: path.stat().st_size for path in FONTS.glob("*-latin.woff2")}
        self.assertEqual(len(sizes), 5)
        self.assertLess(max(sizes.values()), 80_000)
        used = {int(w) for w in re.findall(r"font(?:-weight)?:\s*(\d{3})\b", re.sub(r"@font-face\s*\{[^}]*\}", "", CSS))}
        self.assertTrue(used and all(400 <= weight <= 800 for weight in used), used)

    def test_a_stand_in_keeps_the_place_of_a_late_font(self):
        """Without it a phone page jumped by 0.255 when our font arrived; 0.1 is the most that counts as good."""
        faces = re.findall(r'font-family: "Beonux Sans Fallback";[^}]*font-weight: (\d+) (\d+);\s*size-adjust: [\d.]+%', CSS)
        self.assertEqual(faces, [("100", "599"), ("600", "900")])
        self.assertIn('--sans: "Beonux Sans", "Beonux Sans Fallback",', CSS)

    def test_the_script_keeps_what_the_site_writes(self):
        """Five fonts, saved beside the full ones, with French and the x of Beonux."""
        FakeFont.opened = []
        choice = types.SimpleNamespace
        subset = choice(Options=lambda: choice(layout_features=["kern"]), Subsetter=FakeSubsetter)
        modules = {
            "fontTools": choice(subset=subset),
            "fontTools.ttLib": choice(TTFont=FakeFont),
            "fontTools.varLib": choice(),
            "fontTools.varLib.instancer": choice(instantiateVariableFont=weigh),
        }
        with mock.patch.dict("sys.modules", modules):
            load("subset-fonts")
        self.assertEqual(len(FakeFont.opened), 5)
        for font in FakeFont.opened:
            self.assertLessEqual(set(map(ord, "Aéœ€→ẋ")), font.letters)
            self.assertEqual((font.features, font.saved), (["kern", "tnum"], font.path.with_name(f"{font.path.stem}-latin.woff2")))
            self.assertEqual(font.weights, None if "mono" in font.path.name else (400, 800))


if __name__ == "__main__":
    unittest.main()
