#!/usr/bin/env python3
"""Summarise repertoire metadata: unique subjects, samples and runs.

Refuses to count an invalid table: the MiAIRR checker
(check_metadata.py, non-strict) runs first and any problem
raises ValueError before counting.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_metadata import check as _check_metadata


def summarize(path: Path) -> dict[str, int]:
    problems, _warnings = _check_metadata(path, strict=False)
    if problems:
        raise ValueError("; ".join(problems))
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
    parser.add_argument("table", help="Metadata TSV (validated first)")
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
