import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_metadata import summarize

HEADER = "study_id\tsubject_id\tsample_id\trun_id\n"


class SummarizeMetadataTests(unittest.TestCase):
    def test_unique_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(
                HEADER
                + "S1\tP1\tSA1\tR1\n"
                + "S1\tP1\tSA2\tR2\n"
                + "S1\tP2\tSA3\tR3\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"rows": 3, "subjects": 2, "samples": 3, "runs": 3},
            )

    def test_empty_table_is_refused_by_the_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeMetadataCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_metadata.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_unique_counts(self) -> None:
        result = self._run_cli("S1\tP1\tSA1\tR1\nS1\tP1\tSA2\tR2\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["rows: 2", "subjects: 1", "samples: 2", "runs: 2"],
        )

    def test_cli_empty_table_fails(self) -> None:
        result = self._run_cli("")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class MetadataDistinctToleranceTests(unittest.TestCase):
    CORE = "study_id\tsubject_id\tsample_id\trun_id\n"

    def test_padded_ids_count_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(
                self.CORE + "S1\t P1 \tSA1\tR1\nS1\tP1\tSA2\tR1\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"rows": 2, "subjects": 1, "samples": 2, "runs": 1},
            )


class MetadataCliLinesTests(unittest.TestCase):
    def test_cli_prints_counts_in_fixed_order(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text(
                "study_id\tsubject_id\tsample_id\trun_id\n"
                "S1\tP1\tSA1\tR1\nS2\tP2\tSA2\tR2\n",
                encoding="utf-8",
            )
            script = Path(__file__).resolve().parents[1] / "scripts" / "summarize_metadata.py"
            result = subprocess.run(
                [sys.executable, str(script), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(
                result.stdout.splitlines(),
                ["rows: 2", "subjects: 2", "samples: 2", "runs: 2"],
            )


if __name__ == "__main__":
    unittest.main()
