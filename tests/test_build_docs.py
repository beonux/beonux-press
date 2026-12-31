"""The press documents: from Markdown to LaTeX, and the command that builds and checks them."""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "scripts/build-docs.py"
sys.path.insert(0, str(PROGRAM.parent))
SPEC = importlib.util.spec_from_file_location("build_docs", PROGRAM)
tool = importlib.util.module_from_spec(SPEC)
sys.modules["build_docs"] = tool
SPEC.loader.exec_module(tool)
blocks = sys.modules["tex_blocks"]

# Run the real program as if it was in another repository, so it writes there.
ELSEWHERE = """import pathlib, sys
program, home = sys.argv[1:3]
sys.path.insert(0, str(pathlib.Path(program).parent))
del sys.argv[1:3]
code = compile(open(program, encoding="utf-8").read(), program, "exec")
exec(code, {"__name__": "__main__", "__file__": home + "/scripts/program.py"})
"""
ENGINE = """import os, pathlib, sys
folder = next(arg.split("=")[1] for arg in sys.argv if arg.startswith("-output-directory="))
with open(os.environ["LOG"], "a") as log:
    log.write(sys.argv[-1] + " " + os.environ["TEXINPUTS"] + "\\n")
pathlib.Path(folder, sys.argv[-1]).with_suffix(".pdf").write_bytes(b"%PDF-" + b"0" * 5115)
"""
PLAIN = tool.PressDoc("a/b.md", "dusk", "portrait", "NOTE", "NEW", "Title", "Subtitle")


class TestLatex(unittest.TestCase):
    """What each part of a Markdown page becomes."""

    def body(self, text: str, **more) -> str:
        """The LaTeX for this text in a plain document."""
        return tool.markdown_to_tex_body(text, replace(PLAIN, **more))

    def test_latex_signs_print_as_themselves(self) -> None:
        """Every sign with a meaning in LaTeX is written so that it prints as itself."""
        self.assertEqual(tool.tex_escape("50% & $5 #1 a_b {c}"), r"50\% \& \$5 \#1 a\_b \{c\}")
        self.assertEqual(tool.tex_escape(r"C:\new ~^"), r"C:\textbackslash{}new \textasciitilde{}\textasciicircum{}")
        self.assertEqual(
            tool.tex_escape("a\N{EM DASH}b–c · “d” ‘e’ → 2×"), r"a---b--c \beonuxdot{} ``d'' `e' \beonuxarrow{} 2\beonuxtimes{}"
        )

    def test_inline_marks_become_latex_also_inside_each_other(self) -> None:
        """Code, links, addresses, bold and italic text, also inside each other."""
        for text, expected in (
            ("plain", "plain"),
            ("`a_b`", r"\beonuxcode{a\_b}"),
            ("[50% off](https://a.example/x%20y#z)", r"\href{https://a.example/x\%20y\#z}{50\% off}"),
            ("[the guide](../guide.md)", r"\beonuxkey{the guide}"),
            ("press@beonux.com", r"\href{mailto:press@beonux.com}{press@beonux.com}"),
            ("**run `ls` now** and *rest*", r"\beonuxkey{run \beonuxcode{ls} now} and \emph{rest}"),
        ):
            with self.subTest(text=text):
                self.assertEqual(blocks.convert_inline(text), expected)

    def test_table_rows_keep_the_number_of_columns_of_the_first(self) -> None:
        """Rows keep the number of columns of the first one."""
        got = blocks.render_table(["| Key | Use |", "| :-- | --- |", "| a | b | c |", "| d |"])
        self.assertIn(r"p{0.28\linewidth}", got)
        self.assertIn("\\midrule\na & b \\\\\nd &  \\\\\n\\bottomrule", got)
        self.assertIn(r"p{0.38\linewidth}", blocks.render_table(["| a | b | c |"]))
        self.assertEqual(blocks.render_table(["| a | b | c | d |"]).count("arraybackslash}X"), 4)
        self.assertEqual(blocks.render_table(["| --- | --- |"]), "")

    def test_the_body_follows_in_order_without_the_first_title(self) -> None:
        """The first title goes to the cover, and the rest follows in order."""
        got = self.body(
            "# Title\n---\n**Draft until 1 January**\n\n## Part\n### Detail\nOne\ntwo.\n\n"
            "```sh\nls_a\nls b\n```\n- [ ] do\n- [x] done\n- item\n\n1. first\n2. second\n| a | b |\n"
        )
        self.assertNotIn("Title", got)
        for part in (
            "\\begin{beonuximportant}[DRAFT]\nDraft until 1 January\n\\end{beonuximportant}\n",
            "\\section{Part}\n\\subsection{Detail}\nOne two.\n",
            "\\begin{beonuxcodeblock}\nls\\_a\\\\ls b\n\\end{beonuxcodeblock}\n",
            "\\item[\\beonuxbox] do\n\\item[\\beonuxboxdone] done\n\\item item\n\\end{itemize}\n",
            "\\begin{enumerate}\n\\item first\n\\item second\n\\end{enumerate}\n",
            "\\begin{tabularx}",
        ):
            self.assertIn(part, got)

    def test_a_draft_label_says_draft_once(self) -> None:
        """The label says draft once, and no star is printed."""
        got = self.body("**Draft.** Write first.\n")
        self.assertIn("[DRAFT]\nWrite first.\n", got)

    def test_a_single_sheet_has_no_date_and_one_subtitle(self) -> None:
        """A single sheet has no date and no second subtitle. A French one names its language and keeps signs beside words."""
        english, french = (doc for doc in tool.DOCS if doc.one_sheet)
        for doc in (english, french):
            tex = tool.generate_tex(doc)
            self.assertIn("\\beonuxonesheet\n", tex)
            self.assertIn("\\beonuxDate{}\n", tex)
            self.assertEqual(tex.count(doc.cover_subtitle), 1)
        self.assertIn("\\hypersetup{pdflang={fr}}", tex)
        self.assertEqual(tool.prepared("Quoi ? « Oui » : non", french), "Quoi\u00a0? «\u00a0Oui\u00a0»\u00a0: non")
        self.assertEqual(tool.prepared("What ?", english), "What ?")

    def test_each_slide_shows_the_picture_in_its_language(self) -> None:
        """Both decks have the same five pictures, and a sixth slide without one stops the build."""
        for lang in ("en", "fr"):
            got = self.body("".join(f"## {name}\n" for name in "ABCDE"), is_deck=True, lang=lang)
            self.assertIn(r"\beonuxslide{B}", got)
            names = re.findall(r"assetDir/(\S+)-(\w\w)\.jpg", got)
            self.assertEqual(names, [(name, lang) for name in blocks.SLIDE_PICTURES])
            for name in blocks.SLIDE_PICTURES:
                self.assertTrue((ROOT / f"assets/{name}-{lang}.jpg").is_file(), name)
        with self.assertRaises(IndexError):
            self.body("## A\n" * 6, is_deck=True)

    def test_contact_and_colours_appear_only_when_asked_for(self) -> None:
        """The contact card and the colours are there only when a document asks for them."""
        self.assertEqual(self.body("Text."), "Text.\n")
        self.assertIn("VERIFICATION CONTACT", self.body("Text.", add_desktop_figure=True))
        got = self.body("| Token | Hex |\n| --- | --- |\n| **Porcelain** | `#F2ECE3` |\n", add_brand_swatches=True)
        self.assertIn(r"\beonuxswatch{beonuxPorcelain}\beonuxkey{Porcelain} &", got)
        self.assertIn("beonux-symbol-white.png", got)


class TestCommand(unittest.TestCase):
    """The command, in a small repository of its own with stand-ins for the LaTeX tools."""

    def setUp(self) -> None:
        """Write a page for each document, and an empty folder for the tools."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        for name in ("tex/beonux-press.cls", *(doc.md_rel for doc in tool.DOCS)):
            path = self.home / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Title\nText.\n", encoding="utf-8")
        (self.home / "bin").mkdir()
        self.page = self.home / tool.DOCS[0].md_rel

    def add_tool(self, name: str, text: str) -> None:
        """Add a stand-in for one tool, written in Python."""
        path = self.home / "bin" / name
        path.write_text(f"#!{sys.executable}\n{text}", encoding="utf-8")
        path.chmod(0o755)

    def run_program(self, *args: str) -> tuple[int, str]:
        """Run the command with only the stand-ins on PATH."""
        env = dict(os.environ, PATH=str(self.home / "bin"), LOG=str(self.home / "log"))
        done = subprocess.run(
            [sys.executable, "-c", ELSEWHERE, str(PROGRAM), str(self.home), *args], env=env, capture_output=True, text=True, timeout=30
        )
        return done.returncode, done.stdout + done.stderr

    def fails(self, words: str, *args: str) -> None:
        """The command must fail and say this."""
        status, said = self.run_program(*args)
        self.assertEqual(status, 1, said)
        self.assertIn(words, said)

    def test_each_document_is_set_twice_and_then_passes_the_check(self) -> None:
        """Every document is set twice with the class of this repository, and then passes the check."""
        self.add_tool("xelatex", ENGINE)
        status, said = self.run_program("--build")
        self.assertEqual(status, 0, said)
        self.assertRegex(said, r"\[PDF\] faq/beonux-faq\.pdf +0 page\(s\)  \(5\.0 KB\)")
        runs = (self.home / "log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(runs), 2 * len(tool.DOCS))
        self.assertTrue(all(f" {self.home}/tex:" in run for run in runs), runs)
        self.add_tool("pdfinfo", "print('Title: a\\nPages:   3')")
        self.assertIn("3 page(s)", self.run_program("--build")[1])
        self.assertEqual(self.run_program()[0], 0)
        self.assertIn("OK: verified", self.run_program("--check")[1])

    def test_each_reason_for_a_failed_build_is_named(self) -> None:
        """No class, no LaTeX, an error in LaTeX and a lost PDF are each named."""
        self.fails("No xelatex, pdflatex or lualatex", "--build")
        self.add_tool("lualatex", "print('! Undefined control sequence')\nraise SystemExit(1)")
        self.fails("! Undefined control sequence", "--build")
        self.add_tool("pdflatex", "")
        self.fails("Expected PDF missing", "--build")
        (self.home / "tex/beonux-press.cls").unlink()
        self.fails("Missing tex/beonux-press.cls", "--build")

    def test_lost_old_and_broken_files_are_named(self) -> None:
        """Each file that is lost, old or broken is named."""
        self.fails(f"Missing TeX source: {self.page.relative_to(self.home).with_suffix('.tex')}", "--check")
        self.assertEqual(self.run_program("--render-tex")[0], 0)
        self.fails("Missing rendered PDF", "--check")
        for broken in (b"%PDF-", b"0" * 5000):
            self.page.with_suffix(".pdf").write_bytes(broken)
            self.fails("Invalid PDF file", "--check")
        self.page.write_text("# Title\nOther text.\n", encoding="utf-8")
        self.fails("Stale TeX file", "--check")
        self.page.unlink()
        self.fails("Missing Markdown source", "--check")

    def test_a_line_that_cannot_be_set_is_shown(self) -> None:
        """A line the program does not know is an error that shows it, and does not run for ever."""
        for line in ("#### Too deep", "# Second title", "-----"):
            self.page.write_text(f"# Title\nText.\n{line}\n", encoding="utf-8")
            self.fails(f"Cannot turn this line into LaTeX: {line}", "--render-tex")

    def test_previews_show_each_document_in_a_new_folder(self) -> None:
        """A picture of each document is asked for, in a folder that is made first."""
        target = self.home / "new/previews"
        self.fails("pdftoppm is required", "--previews", str(target))
        self.add_tool("pdftoppm", "import pathlib, sys\npathlib.Path(sys.argv[-1] + '-1.png').write_text(sys.argv[-2])")
        self.assertEqual(self.run_program("--previews", str(target))[0], 0)
        self.assertEqual(len(list(target.glob("*-1.png"))), len(tool.DOCS))
        self.assertEqual((target / "beonux-faq-1.png").read_text(encoding="utf-8"), str(self.home / "faq/beonux-faq.pdf"))


if __name__ == "__main__":
    unittest.main()
