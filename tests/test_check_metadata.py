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


if __name__ == "__main__":
    unittest.main()
