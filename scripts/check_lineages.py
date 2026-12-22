#!/usr/bin/env python3
"""Validate a lineage table (LINEAGES.md).

Checks: unique (candidate, node_id), depth is a non-negative
integer, roots (depth 0) may have empty parent while deeper
nodes must name an existing parent in the same candidate, and
germline_distance is a non-negative number on every row.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED = ["candidate", "node_id", "parent_id", "depth", "germline_distance"]


def check(path: Path) -> list[str]:
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["lineage table has no data rows"]

    nodes: dict[str, set[str]] = defaultdict(set)
    parsed = []
    for number, row in enumerate(rows, start=2):
        candidate = (row.get("candidate") or "").strip()
        node_id = (row.get("node_id") or "").strip()
        parent_id = (row.get("parent_id") or "").strip()
        if not candidate:
            problems.append(f"row {number}: empty candidate")
        if not node_id:
            problems.append(f"row {number}: empty node_id")
        if node_id in nodes[candidate]:
            problems.append(f"row {number}: duplicate node {node_id!r} in candidate {candidate!r}")
        nodes[candidate].add(node_id)
        try:
            depth = int((row.get("depth") or "").strip())
            if depth < 0:
                problems.append(f"row {number}: depth is negative: {depth}")
        except ValueError:
            problems.append(f"row {number}: depth is not an integer: {row.get('depth')!r}")
            depth = -1
        raw_distance = (row.get("germline_distance") or "").strip()
        try:
            distance = float(raw_distance)
            if distance < 0:
                problems.append(f"row {number}: germline_distance is negative: {distance}")
        except ValueError:
            problems.append(f"row {number}: germline_distance is not numeric: {raw_distance!r}")
        parsed.append((number, candidate, node_id, parent_id, depth))

    for number, candidate, node_id, parent_id, depth in parsed:
        if depth == 0:
            continue
        if depth > 0:
            if not parent_id:
                problems.append(f"row {number}: depth {depth} node {node_id!r} has no parent")
            elif parent_id not in nodes[candidate]:
                problems.append(
                    f"row {number}: parent {parent_id!r} of node {node_id!r} not in candidate {candidate!r}"
                )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a lineage table (TSV).")
    parser.add_argument("table", help="Lineage TSV")
    args = parser.parse_args()

    path = Path(args.table)
    if not path.is_file():
        print(f"FAIL: input file not found: {path}")
        return 1
    problems = check(path)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: lineage table satisfies the LINEAGES.md format.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
