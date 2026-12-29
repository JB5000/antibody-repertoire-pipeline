import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_lineages import check

HEADER = "candidate\tnode_id\tparent_id\tdepth\tgermline_distance\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "lineages.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckLineagesTests(unittest.TestCase):
    def test_valid_tree_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "FAM1\troot\t\t0\t0.0\n"
                "FAM1\tchild\troot\t1\t0.02\n"
                "FAM2\troot2\t\t0\t0.01\n",
            )
            self.assertEqual(check(path), [])

    def test_orphan_and_missing_parent_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "FAM1\troot\t\t0\t0.0\n"
                "FAM1\tchild\tghost\t1\t0.02\n"
                "FAM1\tlonely\t\t2\t0.03\n",
            )
            problems = check(path)
            self.assertTrue(any("not in candidate" in p for p in problems))
            self.assertTrue(any("has no parent" in p for p in problems))

    def test_duplicate_node_and_bad_numbers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "FAM1\troot\t\tdeep\t-1\n"
                "FAM1\troot\t\t0\t0.0\n",
            )
            problems = check(path)
            self.assertTrue(any("depth is not an integer" in p for p in problems))
            self.assertTrue(any("germline_distance is negative" in p for p in problems))
            self.assertTrue(any("duplicate node" in p for p in problems))


class CheckLineagesCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_lineages.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("FAM1\troot\t\t0\t0.0\nFAM1\tchild\troot\t1\t0.02\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: lineage table satisfies the LINEAGES.md format.")

    def test_cli_orphan_parent_fails(self) -> None:
        result = self._run_cli("FAM1\troot\t\t0\t0.0\nFAM1\tchild\tghost\t1\t0.02\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))

    def test_cli_missing_file_fails(self) -> None:
        missing = ROOT / "scripts" / "does_not_exist_lineages.tsv"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_lineages.py"), str(missing)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL: input file not found:"))



class LineageParentScopeTests(unittest.TestCase):
    HEADER = "candidate\tnode_id\tparent_id\tdepth\tgermline_distance\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "lineages.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_root_parent_is_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "C1\tn1\tghost\t0\t0.1\n")
            self.assertEqual(check(path), [])

    def test_parent_in_another_candidate_does_not_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "C1\tn1\t\t0\t0.1\nC2\tn2\tn1\t1\t0.2\n")
            problems = check(path)
            self.assertTrue(any("not in candidate 'C2'" in p for p in problems))


class LineageDepthEdgeTests(unittest.TestCase):
    HEADER = "candidate\tnode_id\tparent_id\tdepth\tgermline_distance\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "lineages.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_negative_depth_is_a_single_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "C1\tn1\t\t-1\t0.1\n")
            self.assertEqual(check(path), ["row 2: depth is negative: -1"])

    def test_non_integer_depth_is_a_single_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "C1\tn1\t\tx\t0.1\n")
            self.assertEqual(check(path), ["row 2: depth is not an integer: 'x'"])

    def test_self_parent_passes_the_parent_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "C1\tn1\tn1\t1\t0.1\n")
            self.assertEqual(check(path), [])


if __name__ == "__main__":
    unittest.main()
