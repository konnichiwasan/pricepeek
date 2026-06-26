"""Load listings, normalize, rank, group, and render tables / CSV."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from .models import Product

_TRUE = {"yes", "y", "true", "1", "in stock", "in_stock", "instock"}

# Columns we accept in an input CSV. Extra columns are ignored.
REQUIRED_COLUMNS = {"brand", "product", "grade", "pack_qty", "pack_unit", "price_inr"}


def _to_bool(value: str) -> bool:
    return str(value).strip().lower() in _TRUE


def load_csv(path: str | Path) -> List[Product]:
    """Read a CSV of listings into a list of Product objects.

    Expected headers (case-insensitive):
        brand, product, grade, pack_qty, pack_unit, price_inr,
        [platform], [seller], [in_stock], [date_checked], [url]
    """
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        headers = {h.strip().lower() for h in (reader.fieldnames or [])}
        missing = REQUIRED_COLUMNS - headers
        if missing:
            raise ValueError(
                f"{path} is missing required column(s): {', '.join(sorted(missing))}"
            )
        products: List[Product] = []
        for i, row in enumerate(reader, start=2):  # row 1 is the header
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            if not row.get("brand") and not row.get("product"):
                continue  # skip blank lines
            try:
                products.append(
                    Product(
                        brand=row["brand"],
                        product=row["product"],
                        grade=row.get("grade", "") or "ungraded",
                        pack_qty=float(row["pack_qty"]),
                        pack_unit=row["pack_unit"],
                        price=float(row["price_inr"]),
                        platform=row.get("platform", ""),
                        seller=row.get("seller", ""),
                        in_stock=_to_bool(row.get("in_stock", "yes")),
                        date_checked=row.get("date_checked", ""),
                        url=row.get("url", ""),
                    )
                )
            except (KeyError, ValueError) as exc:
                raise ValueError(f"{path} line {i}: {exc}") from exc
    return products


def rank(
    products: Sequence[Product],
    grade: Optional[str] = None,
    in_stock_only: bool = False,
) -> List[Product]:
    """Return products sorted cheapest-first by normalized per-unit price.

    Optionally filter by grade (case-insensitive) and/or in-stock status.
    """
    items = list(products)
    if grade:
        g = grade.strip().lower()
        items = [p for p in items if p.grade.lower() == g]
    if in_stock_only:
        items = [p for p in items if p.in_stock]
    return sorted(items, key=lambda p: p.per_unit_price)


def group_by_grade(products: Sequence[Product]) -> Dict[str, List[Product]]:
    """Group ranked products by grade, each group sorted cheapest-first."""
    groups: Dict[str, List[Product]] = {}
    for p in products:
        groups.setdefault(p.grade, []).append(p)
    return {g: sorted(items, key=lambda p: p.per_unit_price) for g, items in groups.items()}


def cheapest(products: Sequence[Product], grade: Optional[str] = None) -> Optional[Product]:
    """Single cheapest listing (optionally within a grade), or None if empty."""
    ranked = rank(products, grade=grade, in_stock_only=False)
    return ranked[0] if ranked else None


# --- rendering --------------------------------------------------------------

def _fmt_money(value: float, currency: str = "INR") -> str:
    sym = {"INR": "Rs.", "USD": "$", "EUR": "EUR ", "GBP": "GBP "}.get(currency, "")
    return f"{sym}{value:,.0f}"


def format_table(products: Sequence[Product], top: Optional[int] = None) -> str:
    """Render a dependency-free fixed-width table, cheapest-first."""
    ranked = sorted(products, key=lambda p: p.per_unit_price)
    if top:
        ranked = ranked[:top]
    if not ranked:
        return "(no listings)"

    rows = []
    for i, p in enumerate(ranked, start=1):
        rows.append(
            [
                str(i),
                p.label,
                p.grade,
                _fmt_money(p.price, p.currency),
                f"{_fmt_money(p.per_unit_price, p.currency)}/{p.per_unit_label}",
                p.platform,
                "yes" if p.in_stock else "NO",
            ]
        )

    headers = ["#", "Listing", "Grade", "Price", "Per unit", "Platform", "Stock"]
    widths = [len(h) for h in headers]
    for row in rows:
        for c, cell in enumerate(row):
            widths[c] = max(widths[c], len(cell))

    def line(cells: List[str]) -> str:
        return "  ".join(cell.ljust(widths[c]) for c, cell in enumerate(cells))

    sep = "  ".join("-" * w for w in widths)
    out = [line(headers), sep]
    out += [line(r) for r in rows]
    return "\n".join(out)


def export_csv(products: Sequence[Product], path: str | Path) -> Path:
    """Write ranked listings (with computed per-unit price) to a CSV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(products, key=lambda p: p.per_unit_price)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            ["rank", "brand", "product", "grade", "pack_qty", "pack_unit",
             "price_inr", "per_unit_price", "per_unit", "platform", "seller",
             "in_stock", "date_checked", "url"]
        )
        for i, p in enumerate(ranked, start=1):
            writer.writerow(
                [i, p.brand, p.product, p.grade, p.pack_qty, p.pack_unit,
                 f"{p.price:.2f}", f"{p.per_unit_price:.2f}", p.per_unit_label,
                 p.platform, p.seller, "yes" if p.in_stock else "no",
                 p.date_checked, p.url]
            )
    return path
