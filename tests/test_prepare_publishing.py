"""The last step of the build, and the files that tell Cloudflare how to publish the site."""

import json
import re
import runpy
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ADDRESS = (ROOT / "CNAME").read_text(encoding="utf-8").strip()


def write(path, text=""):
    """Write a file, and the folders above it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class PrepareTests(unittest.TestCase):
    """A small built site, prepared by the program itself."""

    def setUp(self):
        """Pages in two languages, with what the generator leaves behind."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        write(self.site / "404/index.html", "lost")
        write(self.site / "fr/404/index.html", "perdu")
        for name in ("robots.txt", "fr/robots.txt", "404/rss.xml", "news-sitemap.xml", ".well-known/mcp.json"):
            write(self.site / name)

    def prepare(self, *words):
        """Run the program, and return its answer."""
        program = ROOT / "tools/prepare_publishing.py"
        with mock.patch.object(sys, "argv", [str(program), *words]), self.assertRaises(SystemExit) as end:
            runpy.run_path(str(program), run_name="__main__")
        return end.exception.code

    def test_a_lost_visitor_gets_a_page_in_the_language_of_the_address(self):
        """Cloudflare looks for 404.html, from the folder of the address upwards."""
        self.assertEqual(self.prepare(str(self.site)), 0)
        self.assertEqual((self.site / "404.html").read_text(encoding="utf-8"), "lost")
        self.assertEqual((self.site / "fr/404.html").read_text(encoding="utf-8"), "perdu")

    def test_only_files_that_say_something_true_are_kept(self):
        """A second run finds nothing left to do."""
        for _ in range(2):
            self.prepare(str(self.site))
            left = sorted(file.relative_to(self.site).as_posix() for file in self.site.rglob("*") if file.is_file())
            self.assertEqual(
                left,
                [
                    ".assetsignore",
                    ".well-known/security.txt",
                    "404.html",
                    "404/index.html",
                    "_headers",
                    "fr/404.html",
                    "fr/404/index.html",
                    "robots.txt",
                    "security.txt",
                ],
            )

    def test_a_site_without_a_page_for_lost_visitors_is_refused(self):
        """An empty answer would look like a broken site."""
        (self.site / "fr/404/index.html").unlink()
        program = str(ROOT / "tools/prepare_publishing.py")
        with mock.patch.object(sys, "argv", [program, str(self.site)]), self.assertRaises(FileNotFoundError):
            runpy.run_path(program, run_name="__main__")


class HostingTests(unittest.TestCase):
    """The settings agree with each other and with the built site."""

    def test_the_preview_and_the_live_site_have_their_own_addresses(self):
        """Only production answers on the domain, and both show the page for lost visitors."""
        text = (ROOT / "wrangler.jsonc").read_text(encoding="utf-8")
        preview = json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE))
        live = preview["env"]["production"]
        self.assertEqual((preview["name"], preview["workers_dev"]), (live["name"] + "-preview", True))
        self.assertNotIn("routes", preview)
        self.assertEqual(live["routes"], [{"pattern": f"{ADDRESS}/*", "zone_name": "beonux.com"}])
        self.assertFalse(live["workers_dev"])
        for one in (preview, live):
            self.assertEqual(
                one["assets"], {"directory": "./public", "html_handling": "auto-trailing-slash", "not_found_handling": "404-page"}
            )

    def test_nothing_goes_live_from_another_branch_or_without_its_pictures(self):
        """The production step runs on main only, after the picture check, with the locked tool."""
        flow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        steps = re.split(r"\n      - ", flow)
        live = [step for step in steps if "wrangler deploy --env production" in step]
        pictures = [step for step in steps if "make live-pictures" in step]
        self.assertEqual((len(live), len(pictures)), (1, 1))
        for step in live + pictures:
            self.assertIn("if: github.event_name == 'push' && github.ref == 'refs/heads/main'", step)
        self.assertIn("npm ci --prefix tools --ignore-scripts", flow)
        self.assertNotIn("npx", flow)

    def test_the_publishing_tool_is_locked_to_one_version(self):
        """The list and its lock name the same exact version."""
        wanted = json.loads((ROOT / "tools/package.json").read_text(encoding="utf-8"))["devDependencies"]
        locked = json.loads((ROOT / "tools/package-lock.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual(list(wanted), ["wrangler"])
        self.assertEqual(wanted["wrangler"], locked["node_modules/wrangler"]["version"])

    def test_every_page_is_sent_with_the_agreed_security_headers(self):
        """The first block of the header file covers every address and holds the eight agreed names."""
        first, *lines = (ROOT / "assets/worker-headers").read_text(encoding="utf-8").split("\n\n")[0].splitlines()
        self.assertEqual(first, "/*")
        self.assertEqual(
            sorted(line.split(":")[0].strip() for line in lines),
            [
                "Content-Security-Policy",
                "Cross-Origin-Opener-Policy",
                "Cross-Origin-Resource-Policy",
                "Permissions-Policy",
                "Referrer-Policy",
                "X-Content-Type-Options",
                "X-Frame-Options",
                "X-Permitted-Cross-Domain-Policies",
            ],
        )

    def test_the_generator_describes_no_service_that_is_not_there(self):
        """This site has pages, not an interface for programs."""
        agents = tomllib.loads((ROOT / "ssg.toml").read_text(encoding="utf-8"))["agents"]
        self.assertEqual((agents["ai_plugin"], agents["mcp"]["enabled"]), (False, False))

    def test_the_built_site_names_its_security_contact(self):
        """The address in the file is that of this site."""
        contact = (PUBLIC / ".well-known/security.txt").read_text(encoding="utf-8")
        self.assertIn(f"Canonical: https://{ADDRESS}/.well-known/security.txt", contact)
        self.assertIn("Contact: mailto:security@beonux.com", contact)
        for page in ("404.html", "fr/404.html"):
            self.assertIn("<h1", (PUBLIC / page).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
