"""pricepeek: normalize grocery prices to a common per-unit basis and rank them.

Public API:
    from pricepeek import Product, load_csv, normalized_price, rank
"""
from .models import Product, unit_family, normalized_price
from .compare import load_csv, rank, group_by_grade

__version__ = "0.1.0"

__all__ = [
    "Product",
    "unit_family",
    "normalized_price",
    "load_csv",
    "rank",
    "group_by_grade",
    "__version__",
]
