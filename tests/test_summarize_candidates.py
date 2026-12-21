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


if __name__ == "__main__":
    unittest.main()
