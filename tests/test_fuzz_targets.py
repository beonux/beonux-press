"""The fuzz targets, without the fuzzer: their saved inputs, their alarms, and how they start."""

import importlib
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "fuzz"), str(ROOT / "scripts")]
import fuzz_i18n_and_manifest as words  # noqa: E402
import fuzz_observability_and_config as telemetry  # noqa: E402

DIGEST = "a" * 64


class TestFuzzTargets(unittest.TestCase):
    """Each target accepts good and bad input, and raises when a promise is broken."""

    def test_saved_and_broken_inputs_pass_the_telemetry_target(self) -> None:
        """Every saved input of the telemetry target passes, and so does a broken one."""
        seeds = sorted((ROOT / "fuzz/corpus/observability_and_config").iterdir())
        self.assertGreaterEqual(len(seeds), 2)
        for data in [*(seed.read_bytes() for seed in seeds), b"[1]", b"\xff{"]:
            telemetry.check(data)

    def test_a_reader_that_lets_another_format_through_is_caught(self) -> None:
        """A reader that lets another format through is caught."""
        with mock.patch.object(telemetry.observability, "parse_telemetry_json", return_value={"schema": "other"}):
            with self.assertRaisesRegex(ValueError, "schema invariant"):
                telemetry.check(b"{}")

    def test_broken_promises_about_languages_and_lists_are_caught(self) -> None:
        """Each broken promise about languages and file lists is caught."""
        for name, wrong, alarm in (
            ("resolve_locale", "xx", "unexpected locale: xx"),
            ("translate", "", "empty translation"),
            ("validate_sha256_manifest", [("a", "ok")], "digest length"),
            ("validate_sha256_manifest", [(DIGEST, "../up")], "filename safety"),
        ):
            with self.subTest(alarm=alarm), mock.patch.object(words.i18n_catalog, name, return_value=wrong):
                with self.assertRaisesRegex(ValueError, alarm):
                    words.check(b"fr")

    def test_a_target_runs_only_with_the_fuzzer(self) -> None:
        """With the fuzzer there, a target hands it the check; without it, it ends quietly."""
        for target in (words, telemetry):
            fuzzer = types.ModuleType("atheris")
            fuzzer.Setup, fuzzer.Fuzz = mock.Mock(), mock.Mock()
            with self.subTest(target=target.__name__):
                with mock.patch.dict(sys.modules, atheris=fuzzer):
                    importlib.reload(target).main()
                fuzzer.Setup.assert_called_once_with(sys.argv, target.check)
                fuzzer.Fuzz.assert_called_once_with()
                with mock.patch.dict(sys.modules, atheris=None):
                    importlib.reload(target).main()
                fuzzer.Fuzz.assert_called_once_with()

    def test_a_target_without_the_fuzzer_ends_quietly(self) -> None:
        """Each target started by itself, without the fuzzer, ends well and says nothing."""
        for target in (words, telemetry):
            block = "import runpy, sys; sys.modules['atheris'] = None; runpy.run_path(sys.argv[1], run_name='__main__')"
            done = subprocess.run([sys.executable, "-c", block, target.__file__], capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout + done.stderr), (0, ""))


if __name__ == "__main__":
    unittest.main()
