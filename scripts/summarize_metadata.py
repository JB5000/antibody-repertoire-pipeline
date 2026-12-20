#!/usr/bin/env python3
"""Summarise repertoire metadata: unique subjects, samples and runs.

Reads the TSV checked by check_metadata.py and prints the unique
counts the acquisition record states. Assumes the table already
passed the checker.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def summarize(path: Path) -> dict[str, int]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return {
        "rows": len(rows),
        "subjects": len({(r.get("subject_id") or "").strip() for r in rows}),
        "samples": len({(r.get("sample_id") or "").strip() for r in rows}),
        "runs": len({(r.get("run_id") or "").strip() for r in rows}),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Count unique subjects/samples/runs in repertoire metadata (TSV).")
    parser.add_argument("table", help="Validated metadata TSV")
    args = parser.parse_args()

    for key, value in summarize(Path(args.table)).items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
