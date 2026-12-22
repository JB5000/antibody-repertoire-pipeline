import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ["check_metadata.py", "check_candidate_list.py", "check_rearrangements.py", "summarize_metadata.py"]


class MissingFileCliTests(unittest.TestCase):
    def test_scripts_fail_cleanly_on_missing_input(self) -> None:
        for name in SCRIPTS:
            with self.subTest(script=name):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / name), "/nonexistent/missing.tsv"],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("input file not found", result.stdout)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
