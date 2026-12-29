import subprocess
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


class SummarizeRearrangementsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_rearrangements.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_totals_and_loci(self) -> None:
        result = self._run_cli(
            "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
            "s2\tACGT\ttrue\tIGK\tIGKV1\tIGKJ2\tTGTGCG\n"
            "s3\tACGT\tfalse\t\t\t\tTGTGCG\n"
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[:3], ["total: 3", "productive: 2", "unproductive: 1"])
        self.assertEqual(set(lines[3:]), {"locus IGH: 1", "locus IGK: 1"})

    def test_cli_duplicate_id_fails(self) -> None:
        result = self._run_cli(
            "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
            "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
        )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class SpellingToleranceTests(unittest.TestCase):
    def test_productive_spellings_and_padded_locus(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "s1\tACGT\tTRUE\t IGH \tIGHV1\tIGHJ4\tTGT\n"
                "s2\tACGT\tYes\tigh\tIGHV1\tIGHJ4\tTGT\n"
                "s3\tACGT\tt\tIGH\tIGHV1\tIGHJ4\tTGT\n"
                "s4\tACGT\t1\tIGK\tIGKV1\tIGKJ2\tTGT\n"
                "s5\tACGT\tfalse\tIGH\tIGHV1\tIGHJ4\tTGT\n",
            )
            self.assertEqual(
                summarize(path),
                {"total": 5, "productive": 4, "unproductive": 1, "loci": {"IGH": 2, "IGK": 1, "igh": 1}},
            )


if __name__ == "__main__":
    unittest.main()
