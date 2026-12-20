import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_metadata import summarize

HEADER = "study_id\tsubject_id\tsample_id\trun_id\n"


class SummarizeMetadataTests(unittest.TestCase):
    def test_unique_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(
                HEADER
                + "S1\tP1\tSA1\tR1\n"
                + "S1\tP1\tSA2\tR2\n"
                + "S1\tP2\tSA3\tR3\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"rows": 3, "subjects": 2, "samples": 3, "runs": 3},
            )

    def test_empty_table_is_refused_by_the_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
