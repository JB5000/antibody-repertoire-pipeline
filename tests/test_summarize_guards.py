import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_metadata import summarize


class SummarizeGuardTests(unittest.TestCase):
    def test_invalid_table_raises_instead_of_counting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(
                "study_id\tsubject_id\tsample_id\trun_id\n"
                "S1\tP1\tSA1\tR1\n"
                "S1\tP1\tSA1\tR2\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
