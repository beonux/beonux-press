"""The media kit: what is in each archive, and whether its checksums are right."""

import hashlib
import importlib.util
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_build_docs import ELSEWHERE  # noqa: E402

PROGRAM = ROOT / "scripts/package-media-kit.py"
SPEC = importlib.util.spec_from_file_location("media_kit", PROGRAM)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)
DOCUMENTS = [f"{base}{kind}" for base in tool.DOCS for kind in (".pdf", ".tex", ".md")]
PICTURES = [name for _, name in (*tool.LOGOS, *tool.SCREENSHOTS)]
FONTS = [f"assets/_root/fonts/{name}" for name in ("beonux-a.ttf", "beonux-a.woff2", "OFL-Beonux-Sans.txt")]


class TestMediaKit(unittest.TestCase):
    """The kit of a small repository, where each file holds its own name."""

    def setUp(self) -> None:
        """Write the files, and build the kit there."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        for name in (
            *DOCUMENTS,
            *PICTURES,
            *FONTS,
            "tex/beonux-press.cls",
            "tex/fonts/BeonuxSans-Bold.ttf",
            "assets/_root/fonts/beonux-a-latin.woff2",
        ):
            path = self.home / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")
        (self.home / "data").mkdir()
        (self.home / "data/pictures.toml").write_bytes((ROOT / "data/pictures.toml").read_bytes())
        done = subprocess.run([sys.executable, "-c", ELSEWHERE, str(PROGRAM), str(self.home)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.said = done.stdout
        self.out = self.home / "public/downloads"

    def contents(self, name: str) -> dict[str, str]:
        """The files in one archive, and what they hold."""
        with zipfile.ZipFile(self.out / f"beonux-{name}-0.0.1.zip") as archive:
            return {entry: archive.read(entry).decode("utf-8") for entry in archive.namelist()}

    def test_each_archive_has_its_files_and_the_full_kit_has_all(self) -> None:
        """Each archive has its files, and the full kit has them all."""
        logos, pictures = self.contents("logos"), self.contents("screenshots")
        self.assertEqual(sorted(logos.values()), sorted(name for _, name in tool.LOGOS))
        self.assertEqual(sorted(pictures.values()), sorted(name for _, name in tool.SCREENSHOTS))
        documents = self.contents("documents")
        self.assertEqual(documents["Beonux press documents/faq/beonux-faq.pdf"], "faq/beonux-faq.pdf")
        self.assertEqual(documents["Beonux press documents/tex/fonts/OFL.txt"], "assets/_root/fonts/OFL-Beonux-Sans.txt")
        self.assertEqual(len(documents), len(DOCUMENTS) + 3)
        kit = self.contents("press-kit")
        self.assertEqual(set(kit.values()), {*logos.values(), *pictures.values(), *documents.values(), *FONTS})
        self.assertEqual({name.split("/")[0] for name in kit}, {"Beonux media resources"})

    def test_each_document_can_be_fetched_by_itself(self) -> None:
        """Each document can also be fetched by itself."""
        names = {path.name for path in (self.out / "files").iterdir()}
        self.assertEqual(names, {"beonux-press.cls", *(Path(name).name for name in DOCUMENTS)})

    def test_every_archive_and_pdf_has_a_right_checksum(self) -> None:
        """Every archive and PDF has a checksum that is right."""
        lines = (self.out / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 4 + len(tool.DOCS))
        self.assertIn(f"{len(lines)} SHA-256 entries", self.said)
        for line in lines:
            digest, name = line.split("  ")
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest, name)

    def test_this_repository_has_every_file(self) -> None:
        """The program leaves out a file that is not there, so each one it names must be there."""
        self.assertEqual([name for name in (*DOCUMENTS, *PICTURES) if not (ROOT / name).is_file()], [])


if __name__ == "__main__":
    unittest.main()
