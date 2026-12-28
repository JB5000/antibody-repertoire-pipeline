import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_metadata import check

CORE = "study_id\tsubject_id\tsample_id\trun_id\n"
FULL = CORE.rstrip("\n") + "\tdiagnosis\ttissue\tsequencing_platform\tdata_processing\n"


def write(directory: str, name: str, text: str) -> Path:
    path = Path(directory) / name
    path.write_text(text, encoding="utf-8")
    return path


class CheckMetadataTests(unittest.TestCase):
    def test_core_only_passes_with_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", CORE + "S1\tP1\tSA1\tR1\n")
            problems, warnings = check(path, strict=False)
            self.assertEqual(problems, [])
            self.assertEqual(len(warnings), 4)

    def test_core_only_fails_under_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", CORE + "S1\tP1\tSA1\tR1\n")
            problems, _ = check(path, strict=True)
            self.assertEqual(len(problems), 4)

    def test_full_table_passes_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", FULL + "S1\tP1\tSA1\tR1\thealthy\tblood\tILLUMINA\tpipeline v1\n")
            problems, warnings = check(path, strict=True)
            self.assertEqual(problems, [])
            self.assertEqual(warnings, [])

    def test_missing_core_column_and_duplicate_sample_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", "study_id\tsubject_id\tsample_id\nS1\tP1\tSA1\n")
            problems, _ = check(path, strict=False)
            self.assertTrue(any("missing required columns" in p for p in problems))

            dup = write(tmp, "meta2.tsv", CORE + "S1\tP1\tSA1\tR1\nS1\tP1\tSA1\tR2\n")
            problems, _ = check(dup, strict=False)
            self.assertTrue(any("duplicate sample_id" in p for p in problems))


class CheckMetadataCliTests(unittest.TestCase):
    def _run_cli(self, text: str, strict: bool = False) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", text)
            argv = [sys.executable, str(ROOT / "scripts" / "check_metadata.py"), str(path)]
            if strict:
                argv.append("--strict")
            return subprocess.run(argv, capture_output=True, text=True)

    def test_cli_core_only_warns_but_passes(self) -> None:
        result = self._run_cli(CORE + "S1\tP1\tSA1\tR1\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(sum(1 for line in lines if line.startswith("WARN:")), 4)
        self.assertEqual(lines[-1], "OK: metadata carries the required MiAIRR core identifiers.")

    def test_cli_strict_turns_warnings_into_failures(self) -> None:
        result = self._run_cli(CORE + "S1\tP1\tSA1\tR1\n", strict=True)
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))
        self.assertNotIn("OK:", result.stdout)



class MetadataToleranceTests(unittest.TestCase):
    def test_whitespace_sample_id_duplicates_after_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", CORE + "S1\tP1\t SA1 \tR1\nS1\tP1\tSA1\tR2\n")
            problems, _ = check(path, strict=False)
            self.assertTrue(any("duplicate sample_id SA1" in p for p in problems))

    def test_crlf_line_endings_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_bytes(b"study_id\tsubject_id\tsample_id\trun_id\r\nS1\tP1\tSA1\tR1\r\n")
            problems, warnings = check(path, strict=False)
            self.assertEqual(problems, [])
            self.assertEqual(len(warnings), 4)

    def test_extra_columns_are_tolerated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            header = FULL.rstrip("\n") + "\tnote\n"
            path = write(tmp, "meta.tsv", header + "S1\tP1\tSA1\tR1\thealthy\tblood\tILLUMINA\tpipeline v1\tfirst\n")
            problems, warnings = check(path, strict=True)
            self.assertEqual(problems, [])
            self.assertEqual(warnings, [])


class EmptySampleTests(unittest.TestCase):
    def test_two_empty_sample_ids_are_empty_and_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", CORE + "S1\tP1\t\tR1\nS1\tP1\t\tR2\n")
            problems, _ = check(path, strict=False)
            self.assertEqual(sum(1 for p in problems if "empty sample_id" in p), 2)
            self.assertTrue(any("duplicate sample_id" in p for p in problems))

    def test_header_only_table_has_no_data_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "meta.tsv", CORE)
            problems, _ = check(path, strict=False)
            self.assertEqual(problems, ["metadata table has no data rows"])


if __name__ == "__main__":
    unittest.main()
