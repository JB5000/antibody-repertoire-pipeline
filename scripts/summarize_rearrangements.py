#!/usr/bin/env python3
"""Count productive/unproductive rearrangements and loci.

Refuses invalid input: check_rearrangements.py runs first and
any problem raises ValueError before counting. Prints total
rows, productive count, unproductive count, and productive
rows per locus.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_rearrangements import check as _check_rearrangements

TRUTHY = {"true", "t", "yes", "1"}


def summarize(path: Path) -> dict:
    problems = _check_rearrangements(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    productive = [r for r in rows if (r.get("productive") or "").strip().lower() in TRUTHY]
    loci = Counter((row.get("locus") or "").strip() for row in productive)
    return {
        "total": len(rows),
        "productive": len(productive),
        "unproductive": len(rows) - len(productive),
        "loci": dict(sorted(loci.items())),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Count productive rearrangements and loci (validated first).")
    parser.add_argument("table", help="Rearrangement TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"total: {summary['total']}")
    print(f"productive: {summary['productive']}")
    print(f"unproductive: {summary['unproductive']}")
    for locus, count in summary["loci"].items():
        print(f"locus {locus}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
