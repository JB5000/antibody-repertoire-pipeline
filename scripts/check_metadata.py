#!/usr/bin/env python3
"""Check repertoire metadata against the MiAIRR sets (METADATA_FIELDS.md).

Core identifier columns (study_id, subject_id, sample_id, run_id)
are required. One column per remaining MiAIRR set (diagnosis,
tissue, sequencing_platform, data_processing) is expected; in
default mode their absence is a warning carried to the report
limitations, and with --strict it is a failure. Duplicate
sample_id values always fail. Exit 0 means usable as recorded.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["study_id", "subject_id", "sample_id", "run_id"]
EXPECTED_SET_COLUMNS = ["diagnosis", "tissue", "sequencing_platform", "data_processing"]


def check(path: Path, strict: bool) -> tuple[list[str], list[str]]:
    if not path.is_file():
        return [f"input file not found: {path}"], []
    problems: list[str] = []
    warnings: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"], warnings
        rows = list(reader)
    if not rows:
        return ["metadata table has no data rows"], warnings
    for column in EXPECTED_SET_COLUMNS:
        if column not in header:
            message = f"MiAIRR set column absent: {column}"
            (problems if strict else warnings).append(message)
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        for column in REQUIRED:
            if not (row.get(column) or "").strip():
                problems.append(f"row {number}: empty {column}")
        sample_id = (row.get("sample_id") or "").strip()
        if sample_id in seen:
            problems.append(f"row {number}: duplicate sample_id {sample_id}")
        seen.add(sample_id)
    return problems, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Check repertoire metadata TSV against MiAIRR core sets.")
    parser.add_argument("table", help="Metadata TSV exported from the chosen repertoire")
    parser.add_argument("--strict", action="store_true", help="Treat missing MiAIRR set columns as failures")
    args = parser.parse_args()

    problems, warnings = check(Path(args.table), strict=args.strict)
    for warning in warnings:
        print(f"WARN: {warning}")
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: metadata carries the required MiAIRR core identifiers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
