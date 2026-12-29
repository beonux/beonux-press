"""The pictures that a site needs are online before the site is."""

import contextlib
import http.server
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

PROGRAM = Path(__file__).resolve().parents[1] / "tools/live_pictures.py"
SPEC = importlib.util.spec_from_file_location("live_pictures", PROGRAM)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class Server(http.server.BaseHTTPRequestHandler):
    """A small picture server: one file is there, one is not, one is a page, and one is busy for a while."""

    busy = 0

    def do_HEAD(self) -> None:
        """Answer by the name of the file."""
        name, status, kind = self.path.rpartition("/")[2], 200, "image/webp"
        if name.startswith("lost"):
            status = 404
        elif name.startswith("page"):
            kind = "text/html"
        elif name.startswith("busy") and Server.busy:
            Server.busy -= 1
            status = 429
        self.send_response(status)
        self.send_header("Content-Type", kind)
        if status == 429:
            self.send_header("Retry-After", "2")
        self.end_headers()

    def log_message(self, *_: object) -> None:
        """Say nothing."""


class TestLivePictures(unittest.TestCase):
    """What the check finds."""

    def setUp(self) -> None:
        """Start the server and an empty site."""
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.home = f"http://127.0.0.1:{self.server.server_port}/"
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)

    def check(self, *names: str) -> tuple[int, str]:
        """Check a site with these pictures; the waits are written down, not waited."""
        self.site.joinpath("index.html").write_text(" ".join(f'"{self.home}{n}"' for n in names), encoding="utf-8")
        address = re.compile(re.escape(self.home) + r"[\w.-]+")
        said = io.StringIO()
        with mock.patch.object(tool, "ADDRESS", address), mock.patch.object(tool.time, "sleep") as self.slept:
            with contextlib.redirect_stdout(said):
                status = tool.main(str(self.site))
        return status, said.getvalue()

    def test_a_site_with_every_picture_online_passes(self) -> None:
        """A site whose pictures are online passes, and each is asked for once."""
        self.assertEqual(self.check("a.webp", "a.webp", "b.webp"), (0, "2 pictures and films, 0 not online\n"))

    def test_a_lost_picture_or_a_page_in_its_place_is_named(self) -> None:
        """A picture that is not there, or that is a page, stops the site and is named."""
        status, said = self.check("a.webp", "lost.webp", "page.webp")
        self.assertEqual(status, 1)
        self.assertIn("lost.webp: 404", said)
        self.assertIn("page.webp: answers with text", said)
        self.assertIn("3 pictures and films, 2 not online", said)

    def test_a_busy_server_is_asked_again_but_not_for_ever(self) -> None:
        """A busy server is asked again after the time it names, and not for ever."""
        Server.busy = 2
        self.assertEqual(self.check("busy.webp")[0], 0)
        self.assertEqual(self.slept.call_args_list, [mock.call(2), mock.call(2)])
        Server.busy = 4
        self.assertIn("busy.webp: 429", self.check("busy.webp")[1])

    def test_a_server_that_does_not_answer_is_a_fault(self) -> None:
        """A server that does not answer is a fault."""
        with mock.patch.object(tool.urllib.request, "urlopen", side_effect=OSError("no way there")):
            self.assertIn("no way there", self.check("a.webp")[1])

    def test_a_folder_without_pictures_fails(self) -> None:
        """A folder without pictures was not built, so nothing is proved."""
        done = subprocess.run([sys.executable, PROGRAM, self.site], capture_output=True, text=True, check=False)
        self.assertEqual((done.returncode, done.stdout), (1, "0 pictures and films, 0 not online\n"))

    def test_picture_addresses_are_found_and_page_links_are_not(self) -> None:
        """Addresses are found in a list of sizes, in a style and in a script, and links to pages are not."""
        one = "https://cloudcdn.pro/a/x-800-0.0.1.webp"
        self.site.joinpath("a.html").write_text(f'srcset="{one} 800w, https://cloudcdn.pro/a/y.webp 1600w"')
        self.site.joinpath("b.css").write_text("url(https://cloudcdn.pro/a/z.svg) https://cloudcdn.pro/about")
        self.site.joinpath("c.bin").write_bytes(b"\xff")
        self.assertEqual(tool.pictures(self.site), [one, "https://cloudcdn.pro/a/y.webp", "https://cloudcdn.pro/a/z.svg"])


if __name__ == "__main__":
    unittest.main()
