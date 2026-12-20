import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_candidate_list import check

HEADER = "candidate\tsize\thypermutation\tlineage\tcriteria_met\tuncertainty\tunassigned_share\n"
GOOD = "FAM1\t12\t0.05\tdepth 3\tcriteria A,B\tsmall family\t0.13\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "candidates.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckCandidateListTests(unittest.TestCase):
    def test_valid_list_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check(write(tmp, GOOD)), [])

    def test_missing_uncertainty_and_bad_size_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "FAM1\t0\t0.05\tdepth 3\tcriteria A\t\t0.13\n")
            problems = check(path)
            self.assertTrue(any("size must be >= 1" in p for p in problems))
            self.assertTrue(any("empty uncertainty" in p for p in problems))

    def test_inconsistent_unassigned_share_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, GOOD + "FAM2\t3\t0.02\tdepth 1\tcriteria A\tlow depth\t0.20\n")
            problems = check(path)
            self.assertTrue(any("unassigned_share differs" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
