#!/usr/bin/env python3
"""Validate a prioritised candidate list (PRIORITISATION.md).

Expects a TSV with candidate, size, hypermutation, lineage,
criteria_met, uncertainty and unassigned_share. Checks: unique
candidates, integer size >= 1, uncertainty and criteria stated
in words on every row, and one consistent unassigned_share for
the whole repertoire.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = [
    "candidate",
    "size",
    "hypermutation",
    "lineage",
    "criteria_met",
    "uncertainty",
    "unassigned_share",
]


def check(path: Path) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["candidate list has no data rows"]
    seen: set[str] = set()
    shares: set[str] = set()
    for number, row in enumerate(rows, start=2):
        candidate = (row.get("candidate") or "").strip()
        if not candidate:
            problems.append(f"row {number}: empty candidate")
        if candidate in seen:
            problems.append(f"row {number}: duplicate candidate {candidate}")
        seen.add(candidate)
        raw_size = (row.get("size") or "").strip()
        try:
            size = int(raw_size)
            if size < 1:
                problems.append(f"row {number}: size must be >= 1, got {size}")
        except ValueError:
            problems.append(f"row {number}: size is not an integer: {raw_size!r}")
        for column in ("hypermutation", "lineage", "criteria_met", "uncertainty"):
            if not (row.get(column) or "").strip():
                problems.append(f"row {number}: empty {column}")
        share = (row.get("unassigned_share") or "").strip()
        try:
            value = float(share)
            if not (0 <= value <= 1):
                problems.append(f"row {number}: unassigned_share outside 0-1: {value}")
        except ValueError:
            problems.append(f"row {number}: unassigned_share is not numeric: {share!r}")
        shares.add(share)
    if len(shares) > 1:
        problems.append(f"unassigned_share differs between rows: {sorted(shares)}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a prioritised candidate list (TSV).")
    parser.add_argument("table", help="Candidate list TSV")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: candidate list satisfies the prioritisation fields.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
