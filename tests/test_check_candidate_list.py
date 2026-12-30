import subprocess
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


class CheckCandidateListCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_candidate_list.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli(GOOD)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: candidate list satisfies the prioritisation fields.")

    def test_cli_bad_size_and_empty_uncertainty_fail(self) -> None:
        result = self._run_cli("FAM1\t0\t0.05\tdepth 3\tcriteria A\t\t0.13\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("size must be >= 1", result.stdout)
        self.assertIn("empty uncertainty", result.stdout)



class CandidateSizeEdgeTests(unittest.TestCase):
    HEADER = "candidate\tsize\thypermutation\tlineage\tcriteria_met\tuncertainty\tunassigned_share\n"

    def _write(self, directory: str, size: str) -> Path:
        path = Path(directory) / "candidates.tsv"
        path.write_text(
            self.HEADER + f"CAND1\t{size}\thigh\tlin1\tcriteria stated\tuncertainty stated\t0.2\n",
            encoding="utf-8",
        )
        return path

    def test_zero_size_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            problems = check(self._write(tmp, "0"))
            self.assertTrue(any("size must be >= 1, got 0" in p for p in problems))

    def test_signed_size_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check(self._write(tmp, "+3")), [])

    def test_decimal_size_is_not_an_integer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            problems = check(self._write(tmp, "2.5"))
            self.assertTrue(any("size is not an integer: '2.5'" in p for p in problems))


class CandidateShareEdgeTests(unittest.TestCase):
    HEADER = "candidate\tsize\thypermutation\tlineage\tcriteria_met\tuncertainty\tunassigned_share\n"

    def _row(self, candidate: str, share: str) -> str:
        return f"{candidate}\t10\thigh\tlin1\tcriteria stated\tuncertainty stated\t{share}\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "candidates.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_equal_value_different_spelling_differs_as_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, self._row("C1", "0.2") + self._row("C2", "0.20"))
            problems = check(path)
            self.assertTrue(any("unassigned_share differs between rows" in p for p in problems))

    def test_nan_share_is_outside_the_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, self._row("C1", "nan"))
            problems = check(path)
            self.assertTrue(any("unassigned_share outside 0-1: nan" in p for p in problems))

    def test_share_bounds_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zero = self._write(tmp, self._row("C1", "0") + self._row("C2", "0"))
            self.assertEqual(check(zero), [])
            one = self._write(tmp, self._row("C1", "1"))
            self.assertEqual(check(one), [])


if __name__ == "__main__":
    unittest.main()
