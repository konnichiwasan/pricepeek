"""Command-line interface for pricepeek.

Examples
--------
    pricepeek data/almond_flour.csv
    pricepeek data/almond_flour.csv --grade blanched --in-stock
    pricepeek data/almond_flour.csv --by-grade
    pricepeek data/almond_flour.csv --top 5 --export out/ranked.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from . import __version__
from .compare import (
    cheapest,
    export_csv,
    format_table,
    group_by_grade,
    load_csv,
    rank,
)
from .models import Product


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pricepeek",
        description="Normalize grocery prices to a common per-unit basis "
        "(per kg / L / piece) and rank sellers cheapest-first.",
    )
    p.add_argument("data", help="Path to a CSV of listings (see data/almond_flour.csv).")
    p.add_argument("--grade", help="Only compare this grade (e.g. blanched, natural).")
    p.add_argument(
        "--in-stock", action="store_true", help="Exclude out-of-stock listings."
    )
    p.add_argument(
        "--by-grade",
        action="store_true",
        help="Group output by grade instead of one combined table.",
    )
    p.add_argument("--top", type=int, default=None, help="Show only the top N cheapest.")
    p.add_argument(
        "--export", metavar="PATH", help="Also write the ranked result to a CSV file."
    )
    p.add_argument("--no-verdict", action="store_true", help="Hide the summary verdict.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _verdict(products: Sequence[Product]) -> str:
    lines = ["", "VERDICT", "-------"]
    groups = group_by_grade(products)
    for grade, items in sorted(groups.items()):
        in_stock = [p for p in items if p.in_stock]
        best = (in_stock or items)[0]
        flag = "" if best.in_stock else "  (out of stock - next best may differ)"
        lines.append(
            f"Cheapest {grade}: {best.label} at "
            f"Rs.{best.per_unit_price:,.0f}/{best.per_unit_label} "
            f"on {best.platform or 'n/a'}{flag}"
        )
    return "\n".join(lines)


def run(argv: Optional[List[str]] = None) -> int:
    args = _build_parser().parse_args(argv)

    data_path = Path(args.data)
    if not data_path.exists():
        print(f"error: data file not found: {data_path}", file=sys.stderr)
        return 2

    try:
        products = load_csv(data_path)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not products:
        print("No listings found in the data file.", file=sys.stderr)
        return 1

    selected = rank(products, grade=args.grade, in_stock_only=args.in_stock)
    if not selected:
        print("No listings match the given filters.", file=sys.stderr)
        return 1

    if args.by_grade and not args.grade:
        for grade, items in sorted(group_by_grade(selected).items()):
            print(f"\n=== {grade.upper()} ===")
            print(format_table(items, top=args.top))
    else:
        print(format_table(selected, top=args.top))

    if not args.no_verdict:
        print(_verdict(selected))

    if args.export:
        out = export_csv(selected, args.export)
        print(f"\nWrote ranked CSV -> {out}")

    return 0


def main() -> None:  # console-script entry point
    raise SystemExit(run())


if __name__ == "__main__":
    main()
