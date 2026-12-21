import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_rearrangements import summarize

HEADER = "sequence_id\tsequence\tproductive\tlocus\tv_call\tj_call\tjunction\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "rearr.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class SummarizeRearrangementsTests(unittest.TestCase):
    def test_counts_productive_and_loci(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
                "s2\tACGT\ttrue\tIGK\tIGKV1\tIGKJ2\tTGTGCG\n"
                "s3\tACGT\tfalse\t\t\t\tTGTGCG\n",
            )
            self.assertEqual(
                summarize(path),
                {"total": 3, "productive": 2, "unproductive": 1, "loci": {"IGH": 1, "IGK": 1}},
            )

    def test_duplicate_id_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
                "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
