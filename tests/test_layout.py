"""The layout check: how it starts a browser, talks to it, and what it reads from it."""

import importlib.util
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import fake_browser  # noqa: E402
from fake_browser import frame  # noqa: E402

SPEC = importlib.util.spec_from_file_location("layout", ROOT / "scripts/check-readability-and-layout.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)
UPGRADE = b"HTTP/1.1 101 Switching Protocols\r\n\r\n"


class TestConnection(unittest.TestCase):
    """The small WebSocket client, against a server that sends exact bytes."""

    def serve(self, reply: bytes, commands: int = 0) -> str:
        """Answer one client with these bytes, keep the commands it sends, and give the address."""
        self.asked: list[str] = []
        door = socket.create_server(("127.0.0.1", 0))

        def answer() -> None:
            """Read the greeting, reply, then read the commands."""
            guest = door.accept()[0]
            with door, guest, guest.makefile("rb") as stream:
                self.greeting = b"".join(iter(stream.readline, b"\r\n"))
                guest.sendall(reply)
                self.asked += [fake_browser.read_text(stream) for _ in range(commands)]

        thread = threading.Thread(target=answer)
        thread.start()
        self.addCleanup(thread.join)
        return f"ws://127.0.0.1:{door.getsockname()[1]}/page/1"

    def call(self, *frames: bytes, params: dict | None = None) -> dict:
        """Send one command to a server that answers with these frames."""
        client = tool.CDPClient(self.serve(UPGRADE + b"".join(frames), commands=1))
        self.addCleanup(client.close)
        return client.call("Page.enable", params)

    def test_greeting(self) -> None:
        """Only a plain local address is taken, and only a server that agrees."""
        with self.assertRaisesRegex(ValueError, "wss://127.0.0.1:1/"):
            tool.CDPClient("wss://127.0.0.1:1/")
        with self.assertRaisesRegex(RuntimeError, "handshake failed"):
            tool.CDPClient(self.serve(b"HTTP/1.1 101"))
        with self.assertRaisesRegex(RuntimeError, "rejected.*403"):
            tool.CDPClient(self.serve(b"HTTP/1.1 403 Forbidden\r\n\r\n"))
        self.assertTrue(self.greeting.startswith(b"GET /page/1 HTTP/1.1\r\n"))
        self.assertIn(b"Upgrade: websocket\r\n", self.greeting)

    def test_answers(self) -> None:
        """The answer to the command is found among pings, events, parts and masked frames."""
        answer = json.dumps({"id": 1, "result": {"text": "é" * 40}}).encode()
        got = self.call(
            frame(b"", opcode=9),
            frame(b'{"method": "Page.loaded"}'),
            frame(answer[:20], last=False),
            frame(answer[20:], opcode=0, mask=b"abcd"),
        )
        self.assertEqual(got, {"text": "é" * 40})
        self.doCleanups()
        self.assertEqual(json.loads(self.asked[0]), {"id": 1, "method": "Page.enable", "params": {}})

    def test_sizes(self) -> None:
        """Short, middle and long messages arrive whole, both ways."""
        for size in (1, 200, 70_000):
            text = "a" * size
            with self.subTest(size=size):
                got = self.call(frame(json.dumps({"id": 1, "result": {"text": text}}).encode()), params={"text": text})
                self.assertEqual(got, {"text": text})
                self.doCleanups()
                self.assertEqual(json.loads(self.asked[0])["params"], {"text": text})

    def test_faults(self) -> None:
        """An error, a goodbye and a lost connection each say what they are."""
        with self.assertRaisesRegex(RuntimeError, "CDP Page.enable error: .*no such page"):
            self.call(frame(b'{"id": 1, "error": {"message": "no such page"}}'))
        with self.assertRaisesRegex(EOFError, "close frame"):
            self.call(frame(b"", opcode=8))
        with self.assertRaisesRegex(EOFError, "WebSocket closed"):
            self.call(frame(b'{"id": 1}')[:-2])

    def test_close_never_fails(self) -> None:
        """A socket that is already broken does not hide the result."""
        client = tool.CDPClient(self.serve(UPGRADE))
        client.sock.close()
        client.sock = mock.Mock(**{"close.side_effect": OSError("broken")})
        client.close()
        client.sock.close.assert_called_once_with()


class TestBrowser(unittest.TestCase):
    """The whole check, with a stand-in for the browser."""

    def setUp(self) -> None:
        """Put the stand-in on PATH under the name of Chrome, and make a site."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name, "site")
        self.site.mkdir()
        self.chrome = Path(folder.name, "google-chrome-stable")
        self.chrome.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{fake_browser.__file__}" "$@"\n', encoding="utf-8")
        self.chrome.chmod(0o755)
        self.started: list[subprocess.Popen] = []
        self.enterContext(mock.patch.dict(os.environ, PATH=f"{folder.name}:{os.environ['PATH']}"))

    def run_checks(self, fault: str = "") -> dict:
        """Run the check on the front page, and keep the browser it starts."""
        start = subprocess.Popen

        def keep(*args, **options) -> subprocess.Popen:
            """Start a program, and remember it."""
            self.started.append(start(*args, **options))
            return self.started[-1]

        with mock.patch.dict(os.environ, FAKE_BROWSER=fault), mock.patch.object(tool.subprocess, "Popen", keep):
            return tool.run_browser_checks(self.site, ["/"])

    def test_find_browser(self) -> None:
        """The first browser that is there is used, and none is an answer too."""
        self.assertEqual(tool.find_browser(), str(self.chrome))
        with mock.patch.object(tool.Path, "is_file", return_value=False):
            self.assertIsNone(tool.find_browser())
        with mock.patch.object(tool, "find_browser", return_value=None):
            self.assertEqual(self.run_checks(), {})
        self.assertEqual(self.started, [])

    def test_each_page_is_shown_three_ways(self) -> None:
        """A phone, a phone without scripts and a desktop each give their own values."""
        said = {"phone": {"h1Top": 1}, "nojs": {"h1Top": 2}, "desktop": {"h1Top": 3}}
        (self.site / "index.html").write_text(f"<!-- measured {json.dumps(said)} -->", encoding="utf-8")
        shown = self.run_checks()["/"]
        self.assertEqual({mode: values["h1Top"] for mode, values in shown.items()},
                         {"mobile": 1, "mobile_nojs": 2, "desktop": 3})
        self.assertEqual(self.started[0].wait(10), -signal.SIGTERM)

    def test_browser_that_starts_slowly(self) -> None:
        """A browser that answers before it has a page is given time to open one."""
        (self.site / "index.html").write_text("", encoding="utf-8")
        self.assertEqual(self.run_checks("slow")["/"]["mobile"], fake_browser.GOOD)

    def test_browser_that_will_not_stop(self) -> None:
        """A browser that ignores the request to stop is ended."""
        (self.site / "index.html").write_text("", encoding="utf-8")
        self.run_checks("stubborn")
        self.assertEqual(self.started[0].wait(10), -signal.SIGKILL)

    def test_browser_that_never_answers(self) -> None:
        """A program that is not a browser is an error, and not a pass."""
        self.chrome.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        with mock.patch.object(tool.time, "sleep"), self.assertRaisesRegex(RuntimeError, "Could not connect"):
            self.run_checks()


if __name__ == "__main__":
    unittest.main()
