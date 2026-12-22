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


if __name__ == "__main__":
    unittest.main()
