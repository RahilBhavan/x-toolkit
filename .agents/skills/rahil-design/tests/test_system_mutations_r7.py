"""Round-7 red-team system mutations (2026-10-28, F9). Each must make `design_check.py system` fail."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]


def exhibit_token(name, value):
    def mutate(b):
        tokens = json.loads((b / "assets/tokens.json").read_text())
        tokens["exhibit"][name]["$value"]["value"] = value
        (b / "assets/tokens.json").write_text(json.dumps(tokens, indent=2))
    return mutate


def append(rel, text):
    return lambda b: (b / rel).write_text((b / rel).read_text() + text)


MUTATIONS = {
    "exhibit_title_token": exhibit_token("title", 30),
    "exhibit_stamp_token": exhibit_token("stamp", 9),
    "anton_current": append("DESIGN.md", "\nAnton is the current display face.\n"),
    "anton_removed": append("references/formats.md", "\nThe 3.x Anton face is removed from the bundle.\n"),
    "archivo_deleted": lambda b: (b / "assets/fonts/Archivo-VF.ttf").unlink(),
}


class RoundSevenMutationTests(unittest.TestCase):
    def test_every_mutation_fails_through_the_checker(self):
        for name, mutate in MUTATIONS.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                b = Path(tmp) / "b"
                shutil.copytree(SRC, b, ignore=shutil.ignore_patterns("__pycache__", "tests"))
                mutate(b)
                r = subprocess.run([sys.executable, str(b / "scripts/design_check.py"), "system"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, f"{name}: {r.stdout}")

    def test_the_unmutated_bundle_passes(self):
        r = subprocess.run([sys.executable, str(SRC / "scripts/design_check.py"), "system"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
