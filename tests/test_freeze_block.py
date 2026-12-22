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


if __name__ == "__main__":
    unittest.main()
