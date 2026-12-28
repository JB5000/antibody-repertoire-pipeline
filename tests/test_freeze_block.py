import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from freeze_block import freeze_block

CORE = "study_id\tsubject_id\tsample_id\trun_id\n"


class FreezeBlockTests(unittest.TestCase):
    def test_block_counts_and_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(CORE + "S1\tP1\tSA1\tR1\nS1\tP2\tSA2\tR2\n", encoding="utf-8")
            block = freeze_block(path)
            self.assertIn("- rows: 2", block)
            self.assertIn("- subjects: 2", block)
            self.assertIn("- checker: PASS (4 warnings)", block)
            self.assertIn("warning: MiAIRR set column absent: diagnosis", block)

    def test_duplicate_sample_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(CORE + "S1\tP1\tSA1\tR1\nS1\tP1\tSA1\tR2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                freeze_block(path)


class FreezeBlockCliTests(unittest.TestCase):
    def _run_cli(self, text: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(text, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "freeze_block.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_prints_counts_and_warnings(self) -> None:
        result = self._run_cli(CORE + "S1\tP1\tSA1\tR1\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("- checker: PASS (4 warnings)", result.stdout)
        self.assertIn("- warning: MiAIRR set column absent: diagnosis", result.stdout)

    def test_cli_missing_file_fails(self) -> None:
        missing = ROOT / "scripts" / "does_not_exist_meta.tsv"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "freeze_block.py"), str(missing)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



if __name__ == "__main__":
    unittest.main()
