"""The names of headings, the addresses and the links inside the built site."""

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PROGRAM = Path(__file__).resolve().parents[1] / "tools/finish_site.py"
SPEC = importlib.util.spec_from_file_location("finish_site", PROGRAM)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class TestNameHeadings(unittest.TestCase):
    """How headings get their names."""

    def test_each_heading_gets_one_name_of_its_own(self) -> None:
        """A heading gets the name that search uses. A name that is there stays, and none is given twice."""
        page = tool.name_headings(
            '<h2>Où démarrer ?</h2><h3 class="x">A <b>B</b></h3><h2 id="own">C</h2><h2>A B</h2><h2>?</h2>'
        )
        self.assertEqual(
            page,
            '<h2 id="ou-demarrer">Où démarrer ?</h2><h3 class="x" id="a-b">A <b>B</b></h3><h2 id="own">C</h2><h2>A B</h2><h2>?</h2>',
        )

    def test_translations_and_maps_give_the_short_address(self) -> None:
        """Translations and site maps give the short address, and the page for lost visitors is not listed."""
        self.assertEqual(
            tool.tidy_page(
                '<link rel="alternate" hreflang="fr" href="https://x.org/fr/a/index.html"><a href="/b/index.html">'
            ),
            '<link rel="alternate" hreflang="fr" href="https://x.org/fr/a/"><a href="/b/index.html">',
        )
        one, lost = (
            "<url><loc>https://x.org/a/index.html</loc></url>",
            "\n<url>\n<loc>https://x.org/fr/404/</loc>\n</url>",
        )
        self.assertEqual(
            tool.tidy_map(one + lost + one),
            "<url><loc>https://x.org/a/</loc></url>" * 2,
        )

    def test_pictures_have_their_size(self) -> None:
        """PNG, JPEG and SVG; the first one is fetched early, and a size that is there stays."""
        with tempfile.TemporaryDirectory() as folder:
            images = Path(folder, "images")
            images.mkdir()
            (images / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\0\x07\0\0\0\x05")
            (images / "b.jpg").write_bytes(b"\xff\xd8\xff\xe0 \xff\xc2\0\x11\x08\0\x03\0\x04\x03")
            (images / "c.svg").write_bytes(b'<svg viewBox="0 0 12.4 8">')
            (images / "d.txt").write_bytes(b"words")
            page = "".join(f'<img src="/images/{name}" alt="" />' for name in ("a.png", "b.jpg", "c.svg"))
            sized = tool.size_pictures(page + '<img src="/images/d.txt" width="1">', Path(folder))
            self.assertEqual(
                sized,
                '<img src="/images/a.png" width="7" height="5" fetchpriority="high" alt="" />'
                '<img src="/images/b.jpg" width="4" height="3" loading="lazy" alt="" />'
                '<img src="/images/c.svg" width="12" height="8" loading="lazy" alt="" /><img src="/images/d.txt" width="1">',
            )
            with self.assertRaises(AttributeError):
                tool.size_pictures('<img src="/images/d.txt">', Path(folder))

    def test_a_link_is_read_from_the_page_it_is_on(self) -> None:
        """A link is read from the page it is on."""
        self.assertEqual(tool.target("/fr/apps/", "#x"), ("/fr/apps", "x"))
        self.assertEqual(
            tool.target("/fr/apps/", "../security/?q=1#y"), ("/fr/security", "y")
        )
        self.assertEqual(tool.target("/fr/apps/", "/"), ("/", ""))


class TestSite(unittest.TestCase):
    """The program on a small site."""

    def run_on(self, body: str) -> tuple[int, str]:
        """Build a site of two pages and return the result and the words of the program."""
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder)
            (site / "a").mkdir()
            (site / "sitemap.xml").write_text(
                "<url><loc>https://x.org/404/</loc></url>", encoding="utf-8"
            )
            (site / "llms.txt").write_text("x", encoding="utf-8")
            (site / "index.html").write_text(body, encoding="utf-8")
            (site / "a/index.html").write_text("<h2>One</h2>", encoding="utf-8")
            with (
                mock.patch.object(sys, "argv", ["x", folder]),
                contextlib.redirect_stdout(io.StringIO()) as words,
            ):
                return tool.main(), words.getvalue()

    def test_links_that_lead_somewhere_pass(self) -> None:
        """Links to a page, a section, a file and another site pass."""
        links = '<a href="/a/#one"></a><a class="k" href="a/"></a><a href="llms.txt"></a><a href="https://x.org/#z"></a><a href="mailto:a@b.c"></a>'
        self.assertEqual(
            self.run_on(links),
            (0, "[links] 2 pages, 0 links inside the site lead nowhere\n"),
        )

    def test_a_link_that_leads_nowhere_fails_and_is_named(self) -> None:
        """A link to a missing section or page fails, and is named."""
        code, words = self.run_on('<a href="/a/#two"></a><a href="/b/"></a>')
        self.assertEqual(code, 1)
        self.assertIn("/: /a/#two leads to no section", words)
        self.assertIn("/: /b/ leads to no page", words)

    def test_the_site_check_fails_on_an_empty_folder(self) -> None:
        """An empty folder is a fault, not a pass."""
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(sys, "argv", ["x", folder]),
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(tool.main(), 1)

    def test_the_finishing_program_started_by_name_fails_on_an_empty_folder(self) -> None:
        """Run by its name, it returns a fault for a folder without pages."""
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, PROGRAM, folder], capture_output=True, check=False)
        self.assertEqual(run.returncode, 1)


if __name__ == "__main__":
    unittest.main()
