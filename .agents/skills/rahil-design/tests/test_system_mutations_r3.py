"""Round-3 red-team system mutations (2026-10-26). Each must make `design_check.py system` fail."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]


def append(rel, text):
    return lambda b: (b / rel).write_text((b / rel).read_text() + text)


def insert_css(text):
    return append("assets/components.css", "\n" + text + "\n")


MUTATIONS = {
    # D6 version drift forms
    "ver_bare": append("SKILL.md", "\nCurrent release: 3.5.0.\n"),
    "ver_nbhyphen": append("SKILL.md", "\nThis is rahil‑design 3.5.0.\n"),
    "ver_examples_html": lambda b: (b / "examples/old.html").write_text("<footer>Rahil design 3.4.0</footer>"),
    # D5/D7 feed prose
    "feed_space_px": append("references/design.md", "\nOn dense charts, labels can drop to 10 px.\n"),
    "feed_captions": append("references/design.md", "\nCaptions and axis ticks may be 12px in the feed.\n"),
    # D7 headings
    "head_round": append("references/design.md", "\n## Round 5 changes\n\nText.\n"),
    "head_slash_date": append("references/design.md", "\n## 2026/10/26 notes\n\nText.\n"),
    "head_day_month": append("references/design.md", "\n## 26 Oct patch\n\nText.\n"),
    "head_colour_spelling": append("references/formats.md", "\n## Colour\n\nUse the accent once.\n"),
    "head_designmd_dup": append("DESIGN.md", "\n## Typography rules\n\nUse Anton for display.\n"),
    # D3 usage pairs
    "text_chart_highlight": insert_css(".notice{color:var(--chart-highlight)}"),
    "text_chart_grid": insert_css(".caption-x{color:var(--chart-grid)}"),
    "fill_border_text": insert_css("svg text.note{fill:var(--color-border)}"),
    # D1 literal type size
    "literal_size": insert_css(".new-card h2{font-size:19px;letter-spacing:.2em;line-height:.8}"),
}


class RoundThreeMutationTests(unittest.TestCase):
    def test_every_mutation_fails_through_the_checker(self):
        for name, mutate in MUTATIONS.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                b = Path(tmp) / "b"
                shutil.copytree(SRC, b, ignore=shutil.ignore_patterns("__pycache__", "tests"))
                mutate(b)
                r = subprocess.run([sys.executable, str(b / "scripts/design_check.py"), "system"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("FAIL (", r.stdout)


if __name__ == "__main__":
    unittest.main()
