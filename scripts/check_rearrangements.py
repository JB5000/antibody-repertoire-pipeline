#!/usr/bin/env python3
"""Validate an AIRR rearrangement TSV before VDJ/clonotyping analysis.

Required core fields follow the AIRR Community rearrangement
schema (sequence_id unique per file; junction required):
sequence_id, sequence, productive, locus, v_call, j_call,
junction. Productive rows must carry locus and V/J calls;
unproductive rows still need the identifying fields. This
checker validates shape only — assignments are recomputed by
the pipeline against the germline reference sets.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["sequence_id", "sequence", "productive", "locus", "v_call", "j_call", "junction"]
BOOLS = {"true", "false", "t", "f", "yes", "no", "1", "0"}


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
        return ["rearrangement table has no data rows"]
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        values = {c: (row.get(c) or "").strip() for c in REQUIRED}
        for column in ("sequence_id", "sequence", "junction", "productive"):
            if not values[column]:
                problems.append(f"row {number}: empty {column}")
        if values["sequence_id"] in seen:
            problems.append(f"row {number}: duplicate sequence_id {values['sequence_id']}")
        seen.add(values["sequence_id"])
        productive = values["productive"].lower()
        if productive and productive not in BOOLS:
            problems.append(f"row {number}: productive {values['productive']!r} is not a boolean flag")
        if productive in {"true", "t", "yes", "1"}:
            for column in ("locus", "v_call", "j_call"):
                if not values[column]:
                    problems.append(f"row {number}: productive row with empty {column}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an AIRR rearrangement TSV core fields.")
    parser.add_argument("table", help="Rearrangement TSV")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: rearrangement table satisfies the AIRR core fields.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
