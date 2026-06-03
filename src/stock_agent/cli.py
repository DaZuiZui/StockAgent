from __future__ import annotations

import argparse
import pathlib
import sys

from stock_agent.report import load_payload, render_report, safe_report_name, validate_payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stock-agent-report",
        description="Validate stock news JSON and render an HTML report.",
    )
    parser.add_argument("input", type=pathlib.Path, help="Path to news JSON.")
    parser.add_argument("--out", "-o", type=pathlib.Path, help="Output HTML path.")
    parser.add_argument("--title", help="Override the HTML report title.")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Validate the input JSON without writing HTML.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        payload = load_payload(args.input)
        errors = validate_payload(payload)
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1

        if args.check_only:
            stock_count = len(payload.get("stocks", []))
            print(f"OK: {args.input} contains {stock_count} stock entries.")
            return 0

        out_path = args.out or pathlib.Path("reports") / safe_report_name(payload)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(render_report(payload, title=args.title), encoding="utf-8")
        print(f"Wrote {out_path}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
