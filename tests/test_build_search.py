"""The search index and the copies for agents, built from a small site."""

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "tools/build_search.py"
sys.path.insert(0, str(PROGRAM.parent))
SPEC = importlib.util.spec_from_file_location("build_search", PROGRAM)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)

CONFIG = """site_name = "Small"
site_description = "A small site."
[i18n]
default_locale = "en"
locales = ["en", "fr"]
"""


class TestText(unittest.TestCase):
    """How words, prose and headings are taken from a page."""

    def test_accents_endings_and_stop_words_do_not_matter(self) -> None:
        """Accents, endings, stop words and single letters do not matter, and digits stay."""
        self.assertEqual(tool.terms("The Configurations, configured: a 7 b", "en"), ["configurat", "configur", "7"])
        self.assertEqual(tool.terms("Les mises à jour chiffrées", "fr"), ["mis", "jour", "chiffr"])
        self.assertEqual(tool.stem("cable", "en"), "cabl")
        self.assertEqual(tool.stem("bed", "en"), "bed")
        self.assertEqual(tool.slugify("Où démarrer ?"), "ou-demarrer")

    def test_plain_text_keeps_what_a_person_reads(self) -> None:
        """Markup goes, and what a person reads stays."""
        self.assertEqual(
            tool.plain(
                "Read **this** [page](a.md) .\n\n\n- one\n2. two\n\n| Key | Use |\n| --- | :-: |\n| `a` | b |\n"
                '```sh\nrm\n```\n<p class="tab-label">Tab</p><dt>Size</dt><dd>Big</dd>'
            ),
            "Read this page.\none\ntwo\nKey: Use.\na: b.\nSize: Big.",
        )

    def test_a_page_is_cut_at_its_headings(self) -> None:
        """A page is cut at its headings, in Markdown and in HTML."""
        meta = {"headline": "Page", "lead": "Lead."}
        body = 'Start.\n## Set Up\nOne.\n<h3 id="api" class="x">The <b>API</b></h3>\nTwo.\n'
        self.assertEqual(
            tool.sections(meta, body),
            [
                {"a": "", "t": "Page", "md": "Lead.\n\nStart.\n"},
                {"a": "set-up", "t": "Set Up", "md": "\nOne.\n"},
                {"a": "api", "t": "The API", "md": "\nTwo.\n"},
            ],
        )

    def test_comment_in_code_is_not_a_heading(self) -> None:
        """A line with two number signs in a code block stays in its block."""
        body = "Run it.\n```sh\n## Not a heading\nls\n```\nDone.\n"
        found = tool.sections({"headline": "Page"}, body)
        self.assertEqual([section["t"] for section in found], ["Page"])
        self.assertEqual(tool.plain(found[0]["md"]), "Run it.\nDone.")

    def test_the_copy_for_agents_has_markdown_for_html(self) -> None:
        """The copy for agents has Markdown where the page has HTML."""
        body = (
            '<div class="x"><h2 id="a">Keys</h2>\n<p class="code-cap">Shell</p>\n'
            '<strong class="callout-h">Note</strong> Use <code>ls</code> <strong>now</strong>.\n'
            '<ul><li><a href="/b/">B</a></li></ul>\n<a href="/c/">C</a>\n\n\n\n'
            '<dl><div><dt>name</dt><dd><span class="param-type">text</span></dd></div></dl></div>\n'
            '<details class="faq-item"><summary>Why?</summary><div class="faq-answer">So.</div></details>'
        )
        self.assertEqual(
            tool.markdown_copy({"headline": "Page", "lead": "Lead."}, body),
            "# Page\n\n> Lead.\n\n## Keys\n**Shell**\n**Note:** Use `ls` **now**.\n- [B](/b/)\n[C](/c/)\n\n"
            "- name: (text)\n### Why?\n\nSo.\n",
        )


class TestWords(unittest.TestCase):
    """Words that a search also tries."""

    def test_words_that_keep_sharing_sections_are_near(self) -> None:
        """Words that keep sharing sections are near; a word seen once, or a number, is not."""
        parts = [Counter(words.split()) for words in ("boot disk image 7", "boot disk image 7", "wine glass red", "wine glass red", "once")]
        near = tool.neighbours(parts)
        self.assertEqual(
            near,
            {
                "boot": ["disk", "image"],
                "disk": ["boot", "image"],
                "image": ["boot", "disk"],
                "glass": ["red", "wine"],
                "red": ["glass", "wine"],
                "wine": ["glass", "red"],
            },
        )

    def test_nearness_counts_the_same_from_both_sides(self) -> None:
        """Two words are near when they share a third one, and it counts the same from both sides."""
        parts = [Counter(words.split()) for words in ("a b c", "a b c", "a b", "a d", "a d", "e", "e", "f")]
        # b and c each share more with a than with each other. d is only ever beside a, and e is alone.
        self.assertEqual(tool.neighbours(parts), {"a": ["b", "c"], "b": ["a"], "c": ["a"]})

    def test_words_that_share_one_section_are_not_near(self) -> None:
        """One shared section is too little to call two words near."""
        parts = [Counter(words.split()) for words in ("a b c", "a b", "c", "d", "d")]
        self.assertEqual(tool.neighbours(parts), {})

    def test_only_other_words_of_the_pages_are_offered_as_synonyms(self) -> None:
        """Only words that are on a page are offered, and never the word itself."""
        found = tool.synonyms("en", {"remov", "delet"})
        self.assertEqual(found, {"delet": ["remov"], "remov": ["delet"]})


class TestBuild(unittest.TestCase):
    """The command, on a small site in two languages."""

    def setUp(self) -> None:
        """Write the site, and point the program at it."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        (self.home / "ssg.toml").write_text(CONFIG, encoding="utf-8")
        self.write("alpha", "Install the disk", "## Boot disk\nBoot the disk image.\n```sh\nlsblk\n```\n", group_label="Start")
        self.write("beta", "Disk faults", "Boot the disk again.\n")
        self.write("gamma", "Glass", "Wine glass.\n", crumb="Glasses")
        self.write("delta", "Red", "Red glass.\n")
        self.write("empty", "What is it?", "")
        self.write("404", "Lost", "Lost page.\n", layout="404")
        self.write("fr/alpha", "Installer le disque", "Le disque démarre.\n")
        for name, path in (("THEME", ""), ("CONTENT", "content"), ("ASSETS", "assets"), ("ROOT", "assets/_root")):
            self.enterContext(mock.patch.object(tool, name, self.home / path))

    def write(self, name: str, headline: str, body: str, **more: str) -> None:
        """Add one page."""
        path = self.home / "content" / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        meta = {"headline": headline, "locale_path": "/fr/" if name.startswith("fr/") else "/", **more}
        head = "".join(f"{key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in meta.items())
        path.write_text(f"---\n{head}nothing:\n---\n{body}", encoding="utf-8")

    def run_main(self, *args: str) -> tuple[int, str, str]:
        """Run the command, and return its status and what it said."""
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(sys, "argv", ["build", *args]),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            return tool.main(), out.getvalue(), err.getvalue()

    def read(self, name: str) -> str:
        """Read one file of the site."""
        return (self.home / name).read_text(encoding="utf-8")

    def test_a_heading_weighs_more_than_text_and_code(self) -> None:
        """Each section has its words, and a heading weighs more than text and code."""
        self.assertEqual(self.run_main()[0], 0)
        index = json.loads(self.read("assets/search-en.json"))
        self.assertEqual([page["u"] for page in index["pages"]], ["/alpha/", "/beta/", "/delta/", "/empty/", "/gamma/"])
        self.assertEqual([(part["p"], part["a"]) for part in index["s"]], [(0, ""), (0, "boot-disk"), (1, ""), (2, ""), (4, "")])
        self.assertEqual(index["s"][1]["x"], "Boot the disk image.")
        # Section 1: once in the text, 3 for the heading, and 1.5 for the title of the page.
        weights = dict(zip(index["post"]["disk"][::2], index["post"]["disk"][1::2]))
        self.assertEqual(weights[1], 5.5)
        self.assertEqual(index["post"]["lsblk"], [1, 0.3])
        self.assertEqual(json.loads(self.read("assets/search-fr.json"))["lang"], "fr")

    def test_the_closest_page_is_related_first_and_once(self) -> None:
        """The closest page comes first, by its short name when it has one, and only once."""
        self.run_main()
        self.run_main()
        text = self.read("content/alpha.md")
        self.assertIn('related_1_href: "/beta/"\nrelated_1_label: "Disk faults"\n', text)
        self.assertEqual(text.count("related_1_href"), 1)
        self.assertIn('_label: "Glasses"', self.read("content/delta.md"))
        self.assertNotIn("related_", self.read("content/404.md"))

    def test_agents_get_a_list_of_pages_and_a_copy_of_each(self) -> None:
        """Agents get a list of pages by group, one file with all, and a copy of each page."""
        self.run_main()
        llms = self.read("assets/_root/llms.txt")
        self.assertTrue(llms.startswith("# Small\n\n> A small site.\n"))
        self.assertIn("## Start\n\n- [Install the disk](alpha.md): \n\n## Pages\n\n- [Disk faults](beta.md)", llms)
        self.assertIn("Boot the disk image.", self.read("assets/_root/llms-full.txt"))
        self.assertTrue(self.read("assets/_root/fr/alpha.md").startswith("# Installer le disque\n"))
        self.assertFalse((self.home / "assets/_root/404.md").exists())

    def test_a_check_names_old_files_and_changes_nothing(self) -> None:
        """A check changes nothing, names what is old, and tells how to mend it."""
        status, _, said = self.run_main("--check")
        self.assertEqual(status, 1)
        self.assertIn("stale: content/alpha.md\n", said)
        self.assertFalse((self.home / "assets").exists())
        command = next(word for word in said.split() if word.endswith(".py"))
        self.assertTrue((ROOT / command).is_file(), command)
        self.assertRegex(self.run_main()[1], r"\d+ file\(s\) written, [1-9]\d* changed")
        status, text, said = self.run_main("--check")
        self.assertEqual((status, said), (0, ""))
        self.assertRegex(text, r"file\(s\) checked, 0 changed")

    def test_pages_keep_the_reading_order_of_the_repository(self) -> None:
        """Pages keep the reading order of this repository, and others come last."""
        with mock.patch.object(tool, "CONTENT", ROOT / "content"):
            keys = [page[1]["translation_key"] for page in tool.pages_of("en", "en")]
        self.write("alpha", "Second", "", translation_key=keys[1])
        self.write("beta", "First", "", translation_key=keys[0])
        names = [page[0].stem for page in tool.pages_of("en", "en")]
        self.assertEqual(names, ["beta", "alpha", "delta", "empty", "gamma"])

    def test_this_repository_is_fresh(self) -> None:
        """The program started by itself accepts the files in this repository."""
        done = subprocess.run([sys.executable, str(PROGRAM), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
