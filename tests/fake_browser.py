"""A stand-in for Chrome, so the layout check runs without a browser.

It speaks the part of the DevTools protocol that the check uses, and really
fetches each page it is sent to. It cannot lay a page out: the page itself says
what a browser would measure, in a comment such as
`<!-- measured {"phone": {"h1Count": 2}} -->`, for "phone", "desktop" or "nojs".
"""

import json
import os
import re
import signal
import struct
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GOOD = {
    "mainCount": 1, "h1Count": 1, "bodyFontPx": 18, "lineHeightRatio": 1.6, "h1Top": 100, "h1Bottom": 160,
    "leadTop": 180, "leadBottom": 260, "secondaryBeforeMainCopy": False, "mainTextLen": 400,
    "h1Visible": True, "leadVisible": True,
}


def frame(data: bytes, opcode: int = 1, last: bool = True, mask: bytes = b"") -> bytes:
    """Pack one WebSocket frame, with the shortest length field that holds it."""
    flag, size = 0x80 if mask else 0, len(data)
    if size < 126:
        head = bytes([flag | size])
    elif size < 1 << 16:
        head = bytes([flag | 126]) + struct.pack("!H", size)
    else:
        head = bytes([flag | 127]) + struct.pack("!Q", size)
    if mask:
        data = bytes(byte ^ mask[i % 4] for i, byte in enumerate(data))
    return bytes([(0x80 if last else 0) | opcode]) + head + mask + data


def read_text(stream) -> str:
    """Read one frame from a client, which must be whole and masked."""
    first, second = stream.read(2)
    if first != 0x81 or not second & 0x80:
        raise ValueError("a client sends whole, masked text frames")
    size = second & 0x7F
    if size > 125:
        kind, width = ("!H", 2) if size == 126 else ("!Q", 8)
        size = struct.unpack(kind, stream.read(width))[0]
    mask = stream.read(4)
    return bytes(byte ^ mask[i % 4] for i, byte in enumerate(stream.read(size))).decode("utf-8")


class Tab:
    """The one open page, and how it is shown."""

    def __init__(self) -> None:
        self.modes: list[str] = []
        self.phone = self.scripts = True
        self.page = ""

    def answer(self, method: str, params: dict) -> dict:
        """Do what one command asks."""
        if method == "Emulation.setDeviceMetricsOverride":
            self.phone = params["width"] == 390 and params["height"] == 844 and params["mobile"]
        elif method == "Emulation.setScriptExecutionDisabled":
            self.scripts = not params["value"]
        elif method == "Page.navigate":
            with urllib.request.urlopen(params["url"], timeout=5) as reply:
                self.page = reply.read().decode("utf-8")
        elif method == "Runtime.evaluate":
            return {"result": {"value": self.measure()}}
        return {}

    def measure(self) -> dict:
        """Good values, changed by what the page says about this way to show it."""
        said = re.search(r"<!-- measured (.*?) -->", self.page)
        changes = json.loads(said[1]) if said else {}
        mode = "desktop" if not self.phone else "phone" if self.scripts else "nojs"
        return GOOD | changes.get(mode, {})


class Browser(BaseHTTPRequestHandler):
    """The debugging address of the browser."""

    ready = 0.0

    def do_GET(self) -> None:
        """List the pages, or talk to one of them."""
        if self.path == "/json/list":
            address = f"ws://127.0.0.1:{self.server.server_address[1]}/page"
            pages = [{"type": "worker"}]
            if time.monotonic() >= self.ready:
                pages.append({"type": "page", "webSocketDebuggerUrl": address})
            body = json.dumps(pages).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.wfile.write(b"HTTP/1.1 101 Switching Protocols\r\n\r\n")
        self.talk()

    def talk(self) -> None:
        """Answer commands until the client leaves."""
        tab = Tab()
        while self.rfile.peek(1):
            asked = json.loads(read_text(self.rfile))
            event = json.dumps({"method": "Page.event"}).encode()
            result = {"id": asked["id"], "result": tab.answer(asked["method"], asked["params"])}
            self.wfile.write(frame(event) + frame(json.dumps(result).encode()))

    def log_message(self, format: str, *args) -> None:
        """Stay quiet."""


def main() -> None:
    """Start as Chrome does. FAKE_BROWSER names a fault: slow, or stubborn."""
    fault = os.environ.get("FAKE_BROWSER", "")
    port = next(int(arg.split("=")[1]) for arg in sys.argv if arg.startswith("--remote-debugging-port="))
    if fault == "stubborn":
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    if fault == "slow":
        Browser.ready = time.monotonic() + 1
    ThreadingHTTPServer(("127.0.0.1", port), Browser).serve_forever()


if __name__ == "__main__":
    main()
