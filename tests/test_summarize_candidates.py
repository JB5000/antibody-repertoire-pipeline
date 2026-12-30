import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_candidates import summarize

HEADER = "candidate\tsize\thypermutation\tlineage\tcriteria_met\tuncertainty\tunassigned_share\n"


class SummarizeCandidatesTests(unittest.TestCase):
    def test_counts_and_total_size(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.tsv"
            path.write_text(
                HEADER
                + "FAM1\t12\t0.05\tdepth 3\tA\tsmall family\t0.13\n"
                + "FAM2\t3\t0.02\tdepth 1\tA\tlow depth\t0.13\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"candidates": 2, "total_size": 15, "unassigned_share": "0.13"},
            )

    def test_missing_uncertainty_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.tsv"
            path.write_text(HEADER + "FAM1\t12\t0.05\tdepth 3\tA\t\t0.13\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeCandidatesCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.tsv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_candidates.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_summary_lines(self) -> None:
        result = self._run_cli("FAM1\t12\t0.05\tdepth 3\tA\tsmall family\t0.13\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["candidates: 1", "total_size: 12", "unassigned_share: 0.13"],
        )

    def test_cli_invalid_table_fails(self) -> None:
        result = self._run_cli("FAM1\t12\t0.05\tdepth 3\tA\t\t0.13\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class CandidateSummaryToleranceTests(unittest.TestCase):
    HEADER = "candidate\tsize\thypermutation\tlineage\tcriteria_met\tuncertainty\tunassigned_share\n"

    def test_padded_size_and_share_are_read_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.tsv"
            path.write_text(
                self.HEADER
                + "C1\t 5 \thigh\tlin1\tcriteria stated\tuncertainty stated\t 0.2 \n"
                + "C2\t7\thigh\tlin1\tcriteria stated\tuncertainty stated\t0.2\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"candidates": 2, "total_size": 12, "unassigned_share": "0.2"},
            )


if __name__ == "__main__":
    unittest.main()
