#!/usr/bin/env python3
"""Summarise a validated prioritised candidate list.

Refuses invalid input: check_candidate_list.py runs first and
any problem raises ValueError before summarising. Prints the
candidate count, total family size and the repertoire's
unassigned share.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_candidate_list import check as _check_candidate_list


def summarize(path: Path) -> dict:
    problems = _check_candidate_list(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return {
        "candidates": len(rows),
        "total_size": sum(int(row["size"]) for row in rows),
        "unassigned_share": (rows[0].get("unassigned_share") or "").strip() if rows else "",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarise a candidate list TSV (validated first).")
    parser.add_argument("table", help="Candidate list TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for key, value in summary.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
