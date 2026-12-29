import subprocess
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


class CheckRearrangementsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_rearrangements.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("seq1\tACGTACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: rearrangement table satisfies the AIRR core fields.")

    def test_cli_duplicate_id_fails(self) -> None:
        result = self._run_cli(
            "seq1\tACGTACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGTGCG\n"
            "seq1\tTTTTGGGG\tfalse\t\t\t\tTGTGCG\n"
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate sequence_id", result.stdout)



class ProductiveRequirementTests(unittest.TestCase):
    HEADER = "sequence_id\tsequence\tproductive\tlocus\tv_call\tj_call\tjunction\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "rearr.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_unproductive_row_may_leave_locus_and_calls_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "s1\tACGT\tfalse\t\t\t\tTGT\n")
            self.assertEqual(check(path), [])

    def test_productive_row_with_empty_v_call_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "s1\tACGT\ttrue\tIGH\t\tIGHJ4\tTGT\n")
            problems = check(path)
            self.assertTrue(any("productive row with empty v_call" in p for p in problems))

    def test_unproductive_row_still_needs_a_junction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "s1\tACGT\tfalse\t\t\t\t\n")
            problems = check(path)
            self.assertTrue(any("empty junction" in p for p in problems))


class ProductiveFlagSpellingTests(unittest.TestCase):
    HEADER = "sequence_id\tsequence\tproductive\tlocus\tv_call\tj_call\tjunction\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "rearr.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_mixed_case_productive_flags_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp,
                "s1\tACGT\tTrue\tIGH\tIGHV1\tIGHJ4\tTGT\n"
                "s2\tACGT\tYES\tIGK\tIGKV1\tIGKJ2\tTGT\n",
            )
            self.assertEqual(check(path), [])

    def test_numeric_non_boolean_flag_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "s1\tACGT\t2\tIGH\tIGHV1\tIGHJ4\tTGT\n")
            problems = check(path)
            self.assertTrue(any("productive '2' is not a boolean flag" in p for p in problems))

    def test_empty_productive_flag_is_one_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "s1\tACGT\t\tIGH\tIGHV1\tIGHJ4\tTGT\n")
            self.assertEqual(check(path), ["row 2: empty productive"])

    def test_padded_sequence_id_duplicates_after_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp,
                "s1\tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGT\n"
                " s1 \tACGT\ttrue\tIGH\tIGHV1\tIGHJ4\tTGT\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate sequence_id s1" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
