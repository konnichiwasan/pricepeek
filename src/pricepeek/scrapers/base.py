"""Base class and shared types for scrapers."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from ..models import Product


class ScraperNotImplemented(NotImplementedError):
    """Raised by stub scrapers that have not been implemented yet."""


@dataclass
class ScrapeResult:
    """Raw fields a scraper should collect for one listing.

    Convert to a Product via .to_product() once populated.
    """

    brand: str
    product: str
    grade: str
    pack_qty: float
    pack_unit: str
    price: float
    platform: str
    seller: str = ""
    in_stock: bool = True
    url: str = ""
    date_checked: str = ""

    def to_product(self) -> Product:
        return Product(
            brand=self.brand,
            product=self.product,
            grade=self.grade,
            pack_qty=self.pack_qty,
            pack_unit=self.pack_unit,
            price=self.price,
            platform=self.platform,
            seller=self.seller,
            in_stock=self.in_stock,
            date_checked=self.date_checked,
            url=self.url,
        )


class BaseScraper(ABC):
    """Common interface every platform scraper should implement.

    Subclasses must set ``platform`` and implement ``search``. Implementations
    are expected to handle pagination, JS rendering (e.g. Playwright/Selenium),
    pincode selection for quick-commerce, and anti-bot measures themselves.
    """

    platform: str = "base"

    def __init__(self, pincode: Optional[str] = None, timeout: float = 20.0) -> None:
        # pincode matters for quick-commerce (Blinkit/Zepto/Instamart) where
        # both price and availability depend on the serving dark store.
        self.pincode = pincode
        self.timeout = timeout

    @abstractmethod
    def search(self, query: str, max_results: int = 20) -> List[ScrapeResult]:
        """Return listings matching `query`. Must be implemented by subclass."""
        raise ScraperNotImplemented(
            f"{type(self).__name__}.search() is a stub. See scrapers/__init__.py."
        )

    def search_products(self, query: str, max_results: int = 20) -> List[Product]:
        """Convenience wrapper returning Product objects ready for compare.rank()."""
        return [r.to_product() for r in self.search(query, max_results=max_results)]
