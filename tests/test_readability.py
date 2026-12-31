"""The reading check: what it counts, what it reports, and when it fails."""

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import ROOT, load

PROGRAM = ROOT / "scripts/check-readability-and-layout.py"
tool = load("check-readability-and-layout")
readability = load("readability")
# What a browser measures on a page without faults.
GOOD = {
    "mainCount": 1,
    "h1Count": 1,
    "bodyFontPx": 18,
    "lineHeightRatio": 1.6,
    "h1Top": 100,
    "h1Bottom": 160,
    "leadTop": 180,
    "leadBottom": 260,
    "secondaryBeforeMainCopy": False,
    "mainTextLen": 400,
    "h1Visible": True,
    "leadVisible": True,
}

EASY = "The cat sat on the mat. The dog ran to the park."
LONG = "The cat " + "and the dog " * 6 + "sat on the mat."
HARD = "Organisational interoperability necessitates comprehensive standardisation."


def page(body: str, lang: str = "en") -> str:
    """A page with one title and this body."""
    return f'<html lang="{lang}"><body><p>Outside.</p><main><h1>Cats</h1>{body}</main><p>After.</p></body></html>'


def read(html: str):
    """What the check takes from a page."""
    parser = tool.PageTextExtractor()
    parser.feed(html)
    return parser


class TestCounting(unittest.TestCase):
    """Syllables, sentences, words and the score."""

    def test_silent_endings_add_no_syllable(self) -> None:
        """Silent endings do not count, and a word has at least one syllable."""
        for count, known in (
            (readability.count_syllables_en, {"42": 0, "the": 1, "make": 1, "window": 2, "yellow": 2, "computer": 3, "hmmm": 1}),
            (readability.count_syllables_fr, {"42": 0, "les": 1, "parlent": 1, "grandes": 1, "porte": 1, "système": 2, "hmmm": 1}),
        ):
            self.assertEqual({word: count(word) for word in known}, known)

    def test_versions_addresses_and_lone_marks_end_no_sentence(self) -> None:
        """A version, an address or a lone mark does not end or make a sentence."""
        self.assertEqual(readability.split_sentences(" \n "), [])
        self.assertEqual(
            readability.split_sentences("Use 0.0.1 now.  See docs.beonux.com! ... Is it\nup?"),
            ["Use 0.0.1 now.", "See docs.beonux.com!", "Is it up?"],
        )
        self.assertEqual(
            readability.extract_words("A well-known cat's déjà vu, 2 times."), ["A", "well-known", "cat's", "déjà", "vu", "2", "times"]
        )

    def test_reading_ease_matches_the_values_worked_out_by_hand(self) -> None:
        """The two formulas give the values worked out by hand."""
        self.assertEqual(readability.reading_ease([], "en"), (100.0, 0.0, 0, 0.0))
        self.assertEqual(readability.reading_ease(["..."], "en"), (100.0, 0.0, 0, 0.0))
        # Three words of one syllable: 206.835 - 1.015 * 3 - 84.6, and 207 - 1.015 * 3 - 73.6.
        self.assertEqual(readability.reading_ease(["The cat sat."], "en"), (119.2, 3.0, 3, 0.0))
        self.assertEqual(readability.reading_ease(["Le chat dort."], "fr"), (130.4, 3.0, 3, 0.0))

    def test_passive_sentences_are_counted_in_both_languages(self) -> None:
        """Half of these sentences are passive, in each language."""
        self.assertEqual(readability.reading_ease(["The file was written.", "We wrote it."], "en")[3], 50.0)
        self.assertEqual(readability.reading_ease(["Le fichier est vérifié.", "Nous lisons."], "fr")[3], 50.0)


class TestReading(unittest.TestCase):
    """Which text of a page is read."""

    def test_only_prose_is_read(self) -> None:
        """Code, menus and text outside the main part are left out."""
        got = read(
            page(
                '<nav><ul><li><p>Menu</p></li></ul></nav><p class="lead">One <b>two</b>\n three.</p><p> </p><h2> </h2>'
                '<h2>Dogs</h2><pre>code</pre><div class="pager wide"><p>Next</p></div><p>Four.</p>loose',
                "fr-FR",
            )
        )
        self.assertEqual(got.paragraphs, [("lead", "One two three."), ("", "Four.")])
        self.assertEqual(got.headings, ["Cats", "Dogs"])
        self.assertEqual((got.lang, got.main_count, got.h1_count), ("fr", 1, 1))

    def test_classes_tell_which_layout_made_a_page(self) -> None:
        """The layout that made a page is known by its classes."""
        for name, layout in (("hero", "index"), ("error-code", "404"), ("prose", "doc")):
            self.assertEqual(read(page(f'<div class="{name}"></div>')).layout_hint, f"_layouts/{layout}.html")

    def test_a_picture_in_a_skipped_part_does_not_hide_later_text(self) -> None:
        """A picture or a line break in a part that is left out does not hide the text after it."""
        for tag in ('<img src="a.png">', "<br>", "<br/>", "<input>"):
            with self.subTest(tag=tag):
                got = read(page(f"<nav><p>Menu {tag}</p></nav><p>Read{tag} me.</p>"))
                self.assertEqual(got.paragraphs, [("", "Read me.")])


class TestReport(unittest.TestCase):
    """The faults of a whole site, in the report and in the exit status."""

    def setUp(self) -> None:
        """Start with an empty site."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name, "public")
        self.site.mkdir()

    def write(self, name: str, html: str) -> None:
        """Add one page."""
        path = self.site / name / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")

    def audit(self, measured: dict | None = None) -> dict[str, dict]:
        """Audit the site with these values in place of a browser, by address."""
        with mock.patch.object(tool, "run_browser_checks", return_value=measured or {}):
            return {row["route"]: row for row in tool.audit_pages(self.site)}

    def run_main(self, *args: str) -> tuple[int, str]:
        """Run the command on the site without a browser."""
        out = io.StringIO()
        with (
            mock.patch.object(tool, "run_browser_checks", return_value={}),
            mock.patch.object(sys, "argv", ["check", "--public", str(self.site), *args]),
            contextlib.redirect_stdout(out),
        ):
            return tool.main(), out.getvalue()

    def test_each_writing_fault_is_named_with_its_source(self) -> None:
        """Each rule for the text names what it found and who can mend it."""
        for body, fault in (
            (f"<p>{HARD}</p>", "reading-ease "),
            (f"<p>{LONG}</p>", "max-sentence 24w >= 20w (1 long)"),
            ("<p>" + "I ran. " * 5 + "</p>", "paragraph 5 sents > 4"),
            ("<p>" + f"{EASY} " * 5 + "</p>", "opening-answer 60w (must be 1..50w)"),
            ("", "opening-answer 0w (must be 1..50w)"),
            ("<p>It was made. We ran.</p>", "passive-voice 50.0% > 15%"),
        ):
            with self.subTest(fault=fault):
                self.write("", page(body))
                row = self.audit()["/"]
                self.assertTrue(any(said.startswith(fault) for said in row["failures"]), row["failures"])
                self.assertEqual(row["responsible"], ["content (en)"])

    def test_a_page_needs_one_main_part_and_one_title(self) -> None:
        """A page has one main part and one title. Hidden folders are not pages."""
        self.write("", page(f"<p>{EASY}</p>"))
        self.write("404", f"<main><p>{EASY}</p></main><main></main>")
        self.write(".cache", "")
        rows = self.audit()
        self.assertEqual(list(rows), ["/404/", "/"])
        self.assertEqual(rows["/"]["failures"], [])
        self.assertEqual(rows["/404/"]["failures"], ["main-count=2", "h1-count=0"])
        self.assertEqual(rows["/404/"]["responsible"], ["_layouts/404.html", "_layouts/base.html"])

    def test_each_layout_fault_is_named_with_its_view(self) -> None:
        """Each rule for the layout is checked in each way to show the page."""
        self.write("", page(f"<p>{EASY}</p>"))
        for change, fault, phone_only in (
            ({"mainCount": 2}, "main=2", False),
            ({"h1Count": 0}, "h1=0", False),
            ({"bodyFontPx": 15}, "font=15px < 16px", False),
            ({"lineHeightRatio": 1.2}, "lh=1.2 < 1.45", False),
            ({"secondaryBeforeMainCopy": True}, "secondary-before-copy", False),
            ({"leadVisible": False}, "unreadable", False),
            ({"h1Bottom": 845}, "h1-below-fold (y=100..845)", True),
            ({"leadTop": -1}, "lead-below-fold (y=-1..260)", True),
        ):
            for mode in ("mobile", "mobile_nojs", "desktop"):
                with self.subTest(fault=fault, mode=mode):
                    shown = dict.fromkeys(("mobile", "mobile_nojs", "desktop"), GOOD) | {mode: GOOD | change}
                    expected = [] if phone_only and mode == "desktop" else [f"{mode}: {fault}"]
                    self.assertEqual(self.audit({"/": shown})["/"]["failures"], expected)

    def test_the_report_lists_each_page_and_details_those_that_fail(self) -> None:
        """The report has a line for each page, and the details of those that fail."""
        self.write("", page(f"<p>{EASY}</p>"))
        self.write("fr/long", page(f"<p>{LONG}</p>", "fr"))
        rows = list(self.audit({"/": {"mobile_nojs": GOOD, "mobile": GOOD, "desktop": GOOD}}).values())
        target = self.site.parent / "new/report.md"
        tool.write_baseline_markdown(rows, target)
        text = target.read_text(encoding="utf-8")
        self.assertIn("Measured **2** built pages (1 EN, 1 FR). Failing pages: **1**.", text)
        self.assertRegex(text, r"\| `/` \| EN \| .* \| y=100\.\.260 \| \*\*PASS\*\* \| \u2014 \|")
        self.assertRegex(text, r"\| `/fr/long/` \| FR \| .* \| n/a \| \*\*FAIL\*\* \| content \(fr\) \|")
        self.assertIn(f"  - Long sentence (24w): _{LONG}_", text)
        tool.write_baseline_markdown(rows[-1:], target)
        self.assertNotIn("Failing Pages Detail", target.read_text(encoding="utf-8"))

    def test_a_fault_fails_the_command_unless_it_only_records(self) -> None:
        """A fault is an error, unless the run is only there to record it."""
        self.write("", page(f"<p>{EASY}</p>"))
        status, text = self.run_main()
        self.assertEqual(status, 0)
        self.assertRegex(text, r"\[PASS\] / .*mobile_nojs_lead_y=n/a\n\nSummary: 1/1 pages passed, 0 failing\.")
        self.write("bad", page(f"<p>{LONG}</p>"))
        report = self.site.parent / "report.md"
        status, text = self.run_main("--baseline", str(report))
        self.assertEqual(status, 1)
        self.assertRegex(text, r"\[FAIL\] /bad/ .*\n +-> max-sentence 24w .*\[responsible: content \(en\)\]")
        self.assertTrue(report.is_file())
        self.assertEqual(self.run_main("--no-fail")[0], 0)

    def test_a_kept_report_that_is_out_of_date_fails(self) -> None:
        """The test used to write the report again itself, so nobody saw an old one. Pixels differ between computers, and do not count."""
        self.write("", page(f"<p>{EASY}</p>"))
        report = self.site.parent / "report.md"
        self.run_main("--baseline", str(report))
        kept = report.read_text(encoding="utf-8")
        report.write_text(kept.replace("| n/a |", "| y=1..2 |"), encoding="utf-8")
        self.assertEqual(self.run_main("--kept", str(report))[0], 0)
        self.write("", page(f"<p>{EASY} One more.</p>"))
        status, text = self.run_main("--kept", str(report))
        self.assertEqual(status, 1)
        self.assertIn("report.md is out of date for: /. Run: make quality", text)
        self.assertIn("y=1..2", report.read_text(encoding="utf-8"))

    def test_a_site_that_was_not_built_is_reported(self) -> None:
        """The program started by itself says that there is no site."""
        done = subprocess.run([sys.executable, str(PROGRAM), "--public", str(self.site / "none")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn("Built site directory not found", done.stderr)


if __name__ == "__main__":
    unittest.main()
