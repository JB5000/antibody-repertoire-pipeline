import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_rearrangements import check

HEADER = "sequence_id\tsequence\tproductive\tlocus\tv_call\tj_call\tjunction\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "rearr.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckRearrangementsTests(unittest.TestCase):
    def test_valid_rows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "seq1\tACGTACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
                "seq2\tTTTTGGGG\tfalse\t\t\t\tTGTGCG\n",
            )
            self.assertEqual(check(path), [])

    def test_duplicate_id_and_productive_without_calls_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "seq1\tACGTACGT\ttrue\tIGH\t\tIGHJ4\tTGTGCG\n"
                "seq1\tTTTTGGGG\tfalse\t\t\t\tTGTGCG\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate sequence_id" in p for p in problems))
            self.assertTrue(any("productive row with empty v_call" in p for p in problems))

    def test_bad_productive_flag_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "seq1\tACGT\tmaybe\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n")
            self.assertTrue(any("not a boolean flag" in p for p in check(path)))


if __name__ == "__main__":
    unittest.main()
