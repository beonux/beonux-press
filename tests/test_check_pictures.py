# SPDX-License-Identifier: MIT
"""Tests for the check that every picture of Beonux comes from an image."""

import contextlib
import io
import runpy
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_pictures as tool

ADDRESS = "https://cloudcdn.pro/beonux/v1/images/press/"
PICTURES = {
    "files-dark": {"run": 7, "languages": ["en", "fr"], "width": 3456, "height": 2160},
    "start-dark": {"run": 7, "languages": ["en"], "width": 1280, "height": 800},
}


def jpeg(width: int, height: int) -> bytes:
    """The first bytes of a JPEG of this size."""
    return b"\xff\xd8\xff\xc0\x00\x11\x08" + struct.pack(">HH", height, width) + b"\x03"


class TestPictures(unittest.TestCase):
    """A press room of two pages and three files."""

    def setUp(self) -> None:
        """Every picture is there, in the language of its page."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for language, page in tool.GALLERY.items():
            self.write(
                page, f'<img src="{ADDRESS}files-dark-{language}-1280-0.0.1.jpg"> <img src="{ADDRESS}start-dark-en-0.0.1.jpg">'.encode()
            )
        for name, size in (("files-dark-en", (3456, 2160)), ("files-dark-fr", (3456, 2160)), ("start-dark-en", (1280, 800))):
            self.write(f"assets/pictures/{name}.jpg", jpeg(*size))

    def write(self, name: str, data: bytes) -> None:
        """Write one file and its folders."""
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_bytes(data)

    def test_a_press_room_with_listed_pictures_passes(self) -> None:
        """A picture that has one language is shown in it on both pages."""
        self.assertEqual(tool.page_faults(self.root, PICTURES) + tool.file_faults(self.root, PICTURES), [])

    def test_a_picture_that_no_image_gave_is_named(self) -> None:
        """The gallery once offered a file manager that Beonux does not open, and a drawn start screen."""
        page = tool.GALLERY["fr"]
        self.write(page, f'<img src="/images/screen-files.jpg"> <img src="{ADDRESS}files-dark-en-0.0.1.jpg">'.encode())
        self.assertEqual(
            tool.page_faults(self.root, PICTURES),
            [
                f"{page}: files-dark-en is not the picture that the list has for this page",
                f"{page}: files-dark-fr is in the list, and the page leaves it out",
                f"{page}: start-dark-en is in the list, and the page leaves it out",
                f"{page}: /images/screen-files.jpg is in no list",
            ],
        )

    def test_a_file_that_is_missing_small_or_unknown_is_named(self) -> None:
        """So is a picture whose run is not written down."""
        (self.root / "assets/pictures/files-dark-en.jpg").unlink()
        self.write("assets/pictures/files-dark-fr.jpg", jpeg(1280, 800))
        self.write("assets/pictures/old.jpg", jpeg(1, 1))
        pictures = PICTURES | {"start-dark": PICTURES["start-dark"] | {"run": 0}}
        self.assertEqual(
            tool.file_faults(self.root, pictures),
            [
                "start-dark: no run of beonux-core took it",
                "assets/pictures/files-dark-en.jpg is missing",
                "assets/pictures/files-dark-fr.jpg has another size",
                "assets/pictures/old.jpg is in no list",
            ],
        )

    def test_the_command_counts_the_pictures_or_stops(self) -> None:
        """It reads the list of the press room itself."""
        with mock.patch.object(tool, "page_faults", return_value=[]), mock.patch.object(tool, "file_faults", return_value=[]) as files:
            with contextlib.redirect_stdout(io.StringIO()) as said:
                tool.main()
            self.assertIn("pictures, each taken from an image.", said.getvalue())
            files.return_value = ["a fault"]
            with self.assertRaisesRegex(SystemExit, "a fault"):
                tool.main()

    def test_the_press_room_itself_shows_and_packs_only_listed_pictures(self) -> None:
        """The pages, the files and the list agree."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            runpy.run_path(str(tool.ROOT / "scripts/check_pictures.py"), run_name="__main__")
        self.assertRegex(said.getvalue(), r"\[pictures\] \d+ pictures")


if __name__ == "__main__":
    unittest.main()
