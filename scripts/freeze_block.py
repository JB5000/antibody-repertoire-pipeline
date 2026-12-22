#!/usr/bin/env python3
"""Emit the draft freeze-record block for repertoire metadata.

Runs the MiAIRR checker and the counter, then prints the count
lines for the acquisition record. Core problems refuse the
block (ValueError); missing optional MiAIRR set columns are
listed as warnings to carry into the limitations.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_metadata import check as _check_metadata
from summarize_metadata import summarize as _summarize_metadata


def freeze_block(path: Path) -> str:
    problems, warnings = _check_metadata(path, strict=False)
    if problems:
        raise ValueError("; ".join(problems))
    counts = _summarize_metadata(path)
    lines = ["## Freeze record (from validated metadata)", ""]
    for key in ("rows", "subjects", "samples", "runs"):
        lines.append(f"- {key}: {counts[key]}")
    lines.append(f"- checker: PASS ({len(warnings)} warnings)")
    for warning in warnings:
        lines.append(f"- warning: {warning}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the antibody freeze-record block from metadata TSV.")
    parser.add_argument("table", help="Metadata TSV (validated first)")
    args = parser.parse_args()

    try:
        print(freeze_block(Path(args.table)))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
