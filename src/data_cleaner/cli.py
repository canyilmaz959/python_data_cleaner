"""Command-line interface for Python Data Cleaner."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from .analyzer import analyze
from .cleaner import clean_data, resolve_duplicate_subset
from .exceptions import CleanerError
from .exporter import export_data, validate_distinct_paths
from .reader import read_file
from .reporter import build_report, export_report_json, print_report


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="python main.py",
        description="Analyze and clean CSV or XLSX data files.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser(
        "inspect",
        help="Analyze a file without changing it.",
    )
    inspect_parser.add_argument("input", help="Input CSV or XLSX file")
    inspect_parser.add_argument("--sheet", default="0", help="XLSX sheet name or index")
    inspect_parser.add_argument("--separator", help="CSV separator")
    inspect_parser.add_argument("--encoding", help="CSV text encoding")

    clean_parser = subparsers.add_parser(
        "clean",
        help="Clean a file and export the result.",
    )
    clean_parser.add_argument("input", help="Input CSV or XLSX file")
    clean_parser.add_argument("--output", required=True, help="Output CSV or XLSX file")
    clean_parser.add_argument("--sheet", default="0", help="XLSX sheet name or index")
    clean_parser.add_argument("--separator", help="CSV separator")
    clean_parser.add_argument("--encoding", help="CSV text encoding")
    clean_parser.add_argument(
        "--remove-duplicates",
        action="store_true",
        help="Remove duplicate rows.",
    )
    clean_parser.add_argument(
        "--duplicate-subset",
        help="Comma-separated column names used to find duplicate records.",
    )
    clean_parser.add_argument(
        "--trim-whitespace",
        action="store_true",
        help="Trim leading and trailing text whitespace.",
    )
    clean_parser.add_argument(
        "--normalize-columns",
        action="store_true",
        help="Normalize and uniquely rename columns.",
    )
    clean_parser.add_argument(
        "--remove-empty-rows",
        action="store_true",
        help="Remove completely empty rows.",
    )
    clean_parser.add_argument(
        "--remove-empty-columns",
        action="store_true",
        help="Remove completely empty columns.",
    )
    clean_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing files.",
    )
    clean_parser.add_argument(
        "--report",
        action="store_true",
        help="Print a cleaning report.",
    )
    clean_parser.add_argument(
        "--json-report",
        help="Write an optional privacy-safe JSON report to this path.",
    )
    clean_parser.add_argument(
        "--force-overwrite",
        action="store_true",
        help="Explicitly approve overwriting an existing output file.",
    )
    return parser


def parse_sheet(value: str) -> int | str:
    """Convert a numeric sheet argument to an index."""
    try:
        return int(value)
    except ValueError:
        return value


def run_inspect(args: argparse.Namespace) -> int:
    frame = read_file(
        args.input,
        sheet_name=parse_sheet(args.sheet),
        separator=args.separator,
        encoding=args.encoding,
    )
    quality = analyze(frame)
    print(f"Source file: {args.input}")
    print(f"Total rows: {quality['total_rows']}")
    print(f"Total columns: {quality['total_columns']}")
    print(f"Duplicate rows: {quality['duplicate_rows']}")
    print(f"Empty rows: {quality['empty_rows']}")
    print(f"Empty columns: {quality['empty_columns']}")
    print(
        "Duplicate column names: "
        + (
            ", ".join(quality["duplicate_column_names"])
            or "none"
        )
    )
    print("Columns:")
    for column in quality["column_details"]:
        label = column["report_key"]
        print(
            f"  - {label}: "
            f"type={column['data_type']}, missing={column['missing_values']} "
            f"({column['missing_percentage']:.2f}%)"
        )
    return 0


def run_clean(args: argparse.Namespace) -> int:
    if args.json_report:
        validate_distinct_paths(args.input, args.output, args.json_report)

    frame = read_file(
        args.input,
        sheet_name=parse_sheet(args.sheet),
        separator=args.separator,
        encoding=args.encoding,
    )
    initial = analyze(frame)

    subset = None
    if args.duplicate_subset:
        requested_subset = [
            name.strip()
            for name in args.duplicate_subset.split(",")
            if name.strip()
        ]
        subset = resolve_duplicate_subset(
            frame,
            requested_subset,
            normalize_columns=args.normalize_columns,
        )
        if not subset:
            raise CleanerError("Duplicate subset must include at least one column.")

    cleaned, operations = clean_data(
        frame,
        remove_duplicates=args.remove_duplicates,
        duplicate_subset=subset,
        trim_whitespace_values=args.trim_whitespace,
        normalize_columns=args.normalize_columns,
        remove_empty_rows_flag=args.remove_empty_rows,
        remove_empty_columns_flag=args.remove_empty_columns,
    )
    final = analyze(cleaned)
    if args.remove_duplicates:
        rows_before_deduplication = initial["total_rows"]
        if args.remove_empty_rows:
            rows_before_deduplication -= initial["empty_rows"]
        found_duplicates = rows_before_deduplication - final["total_rows"]
        removed_duplicates = found_duplicates
    else:
        found_duplicates = initial["duplicate_rows"]
        removed_duplicates = 0

    if args.dry_run:
        report = build_report(
            source_name=Path(args.input).name,
            initial=initial,
            final=final,
            found_duplicates=found_duplicates,
            removed_duplicates=removed_duplicates,
            operations=operations,
            output_name=None,
            result="Dry-run; no files were changed.",
        )
        print("Dry-run: no source or output files will be changed.")
        print(
            "Planned operations: "
            + (", ".join(operations) or "none")
        )
        print(f"Estimated rows: {initial['total_rows']} -> {final['total_rows']}")
        print(
            f"Estimated columns: "
            f"{initial['total_columns']} -> {final['total_columns']}"
        )
        if args.report:
            print_report(report)
        return 0

    output_path = export_data(
        cleaned,
        args.output,
        args.input,
        overwrite=args.force_overwrite,
    )
    report = build_report(
        source_name=Path(args.input).name,
        initial=initial,
        final=final,
        found_duplicates=found_duplicates,
        removed_duplicates=removed_duplicates,
        operations=operations,
        output_name=output_path.name,
        result="Success",
    )
    if args.report:
        print_report(report)
    if args.json_report:
        export_report_json(report, args.json_report)
        print(f"JSON report: {args.json_report}")
    print(f"Created output: {output_path}")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            return run_inspect(args)
        return run_clean(args)
    except (CleanerError, FileNotFoundError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
