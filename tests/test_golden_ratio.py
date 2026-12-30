"""One number, 1.618, gives the spaces, the sizes of text and the widths of the page."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = re.sub(r"/\*.*?\*/", "", (ROOT / "_layouts/styles.css").read_text(encoding="utf-8"), flags=re.DOTALL)
PHI = 1.618
# The styles write three decimals, and the last one may be rounded either way.
ROUNDED = 0.002


def scale(name: str) -> dict[str, float]:
    """The steps of one scale and their size in rem."""
    return {step: float(size) for step, size in re.findall(rf"--{name}-([\w-]+):\s*([\d.]+)rem;", CSS)}


class TestGoldenRatio(unittest.TestCase):
    """Each scale against the powers of the golden ratio."""

    def test_each_space_is_the_golden_ratio_times_the_one_before(self) -> None:
        """Seven spaces, from two steps below 1rem to four above it."""
        spaces = scale("space")
        self.assertEqual(list(spaces), ["3xs", "2xs", "s", "m", "l", "xl", "2xl"])
        for power, (step, size) in enumerate(spaces.items(), -2):
            with self.subTest(step=step):
                self.assertAlmostEqual(size, PHI**power, delta=ROUNDED * max(1, size))

    def test_each_text_size_is_the_root_of_the_ratio_times_the_one_before(self) -> None:
        """Seven sizes. Two steps up are one golden ratio."""
        sizes = scale("step")
        self.assertEqual(list(sizes), ["-1", "0", "1", "2", "3", "4", "5"])
        for step, size in sizes.items():
            with self.subTest(step=step):
                self.assertAlmostEqual(size, PHI ** (int(step) / 2), delta=ROUNDED * max(1, size))

    def test_the_page_is_the_text_times_the_golden_ratio(self) -> None:
        """The two columns beside the text follow from the same number."""
        for rule in (
            "--phi: 1.618;",
            "--wide: calc(var(--measure) * var(--phi));",
            "--side: calc(var(--measure) * 0.382);",
            "--toc: calc(var(--measure) * 0.382 * 0.618);",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, CSS)

    def test_the_lines_of_a_text_stand_a_golden_ratio_apart(self) -> None:
        """The page gives this to every text that names no other height."""
        page = re.search(r"\nhtml \{(.*?)\n\}", CSS, re.DOTALL)
        self.assertIsNotNone(page)
        self.assertIn("line-height: 1.618;", page.group(1))


if __name__ == "__main__":
    unittest.main()
