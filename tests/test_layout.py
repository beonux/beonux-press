"""The layout check: what it asks a browser, and what it does without one."""

import contextlib
import unittest
import urllib.request
from unittest import mock

from support import folder, load, write

tool = load("check-readability-and-layout")


class Chrome:
    """Really fetch each page, and answer with its text and the way it was shown."""

    def call(self, method, params):
        """Do what one command asks."""
        if method == "Emulation.setDeviceMetricsOverride":
            self.size = (params["width"], params["height"], params["mobile"])
        elif method == "Emulation.setScriptExecutionDisabled":
            self.scripts = not params["value"]
        elif method == "Page.navigate":
            with urllib.request.urlopen(params["url"], timeout=5) as reply:
                self.page = reply.read().decode()
        elif params["expression"] == "document.readyState":
            return {"result": {"value": "complete"}}
        else:
            return {"result": {"value": (self.page, *self.size, self.scripts)}}
        return {}


class TestLayout(unittest.TestCase):
    """How the pages are shown."""

    def test_each_page_is_shown_three_ways(self):
        """A phone, a phone without scripts and a desktop each give their own values, in batches."""
        site, routes, started = folder(self), [f"/{name}/" for name in "abcd"], []
        for route in routes:
            write(site / route.strip("/") / "index.html", route)

        def page(browser):
            """Count the browsers."""
            started.append(browser)
            return contextlib.nullcontext(Chrome())

        with mock.patch.object(tool, "headless_page", page), mock.patch.object(tool, "find_browser", return_value="chrome"):
            shown = tool.run_browser_checks(site, routes)
        self.assertEqual(
            shown,
            {
                route: {
                    "mobile": (route, 390, 844, True, True),
                    "mobile_nojs": (route, 390, 844, True, False),
                    "desktop": (route, 1440, 900, False, True),
                }
                for route in routes
            },
        )
        self.assertEqual(started, ["chrome"] * 2)

    def test_a_layout_check_without_chrome_fails(self):
        """A layout that nobody looked at has not passed."""
        with mock.patch.object(tool, "find_browser", return_value=None), self.assertRaisesRegex(SystemExit, "no Chrome found"):
            tool.run_browser_checks(folder(self), ["/"])


if __name__ == "__main__":
    unittest.main()
