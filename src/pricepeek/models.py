"""Data model and unit normalization.

The whole point of this tool is to make prices comparable. A 200 g pouch at
Rs.550 and a 1 kg pack at Rs.1250 are impossible to compare by sticker price,
but trivial to compare once both are expressed as Rs./kg.

We support three unit *families*:

    weight  -> base gram,        displayed per kg
    volume  -> base millilitre,  displayed per L
    count   -> base piece,       displayed per piece

Add more units to the maps below if you need them.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

# --- Unit -> base-unit conversion factors -----------------------------------
# base units: weight=gram, volume=millilitre, count=piece
_WEIGHT: Dict[str, float] = {
    "mg": 0.001, "g": 1.0, "gm": 1.0, "gms": 1.0, "gram": 1.0, "grams": 1.0,
    "kg": 1000.0, "kgs": 1000.0, "kilogram": 1000.0, "kilograms": 1000.0,
}
_VOLUME: Dict[str, float] = {
    "ml": 1.0, "milliliter": 1.0, "millilitre": 1.0,
    "l": 1000.0, "ltr": 1000.0, "liter": 1000.0, "litre": 1000.0,
}
_COUNT: Dict[str, float] = {
    "piece": 1.0, "pieces": 1.0, "pc": 1.0, "pcs": 1.0,
    "unit": 1.0, "units": 1.0, "n": 1.0, "count": 1.0, "ct": 1.0,
}

UNIT_FAMILIES: Dict[str, Dict[str, float]] = {
    "weight": _WEIGHT,
    "volume": _VOLUME,
    "count": _COUNT,
}

# family -> (display label, how many base units in one display unit)
DISPLAY_BASE: Dict[str, Tuple[str, float]] = {
    "weight": ("kg", 1000.0),
    "volume": ("L", 1000.0),
    "count": ("piece", 1.0),
}


class UnitError(ValueError):
    """Raised when a unit string is not recognised."""


def unit_family(unit: str) -> str:
    """Return the family ('weight' | 'volume' | 'count') for a unit string."""
    u = unit.strip().lower()
    for family, table in UNIT_FAMILIES.items():
        if u in table:
            return family
    raise UnitError(
        f"Unknown unit {unit!r}. Known units: "
        + ", ".join(sorted(k for t in UNIT_FAMILIES.values() for k in t))
    )


def normalized_price(price: float, qty: float, unit: str) -> Tuple[float, str]:
    """Convert (price for `qty` `unit`) into price per display unit.

    Returns (price_per_display_unit, display_label), e.g. (1250.0, "kg").

    >>> normalized_price(550, 200, "g")
    (2750.0, 'kg')
    >>> normalized_price(1250, 1, "kg")
    (1250.0, 'kg')
    """
    if qty <= 0:
        raise ValueError(f"Quantity must be positive, got {qty!r}")
    if price < 0:
        raise ValueError(f"Price must be non-negative, got {price!r}")
    family = unit_family(unit)
    factor = UNIT_FAMILIES[family][unit.strip().lower()]
    base_qty = qty * factor  # in grams / ml / pieces
    label, base_per_display = DISPLAY_BASE[family]
    qty_in_display = base_qty / base_per_display
    return price / qty_in_display, label


@dataclass
class Product:
    """A single priced listing of a product on one seller/platform."""

    brand: str
    product: str
    grade: str
    pack_qty: float
    pack_unit: str
    price: float
    platform: str = ""
    seller: str = ""
    in_stock: bool = True
    date_checked: str = ""
    url: str = ""
    currency: str = "INR"

    # computed lazily / on demand
    per_unit_price: float = field(init=False, default=0.0)
    per_unit_label: str = field(init=False, default="")

    def __post_init__(self) -> None:
        self.per_unit_price, self.per_unit_label = normalized_price(
            self.price, self.pack_qty, self.pack_unit
        )

    @property
    def family(self) -> str:
        return unit_family(self.pack_unit)

    @property
    def label(self) -> str:
        """Human label for the listing, e.g. 'Urban Platter Fine ... (1 kg)'."""
        qty = int(self.pack_qty) if self.pack_qty == int(self.pack_qty) else self.pack_qty
        return f"{self.brand} {self.product} ({qty} {self.pack_unit})"
