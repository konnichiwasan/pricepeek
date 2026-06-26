"""Blinkit (quick-commerce) scraper STUB.

Quick-commerce is the hardest case: price AND availability depend on the dark
store serving a given pincode, so you must set a delivery location before
searching. Product pages are client-rendered; only some meta tags (title,
og:image, "similar products") are present in the initial HTML.

The same pattern applies to Zepto and Swiggy Instamart -- copy this file and
swap the base URL + selectors.
"""
from __future__ import annotations

from typing import List

from .base import BaseScraper, ScrapeResult, ScraperNotImplemented


class BlinkitScraper(BaseScraper):
    platform = "Blinkit"
    SEARCH_URL = "https://blinkit.com/s/?q={query}"

    def search(self, query: str, max_results: int = 20) -> List[ScrapeResult]:
        if not self.pincode:
            raise ScraperNotImplemented(
                "Blinkit requires a delivery pincode (price/stock are location "
                "bound). Pass pincode=... and set the location before searching."
            )
        # TODO: with a headless browser, set the delivery location to self.pincode,
        # run the search, and parse each tile for name, pack size, price, MRP,
        # discount, and in-stock flag. Note items frequently show "Out of stock".
        raise ScraperNotImplemented(
            "BlinkitScraper.search() is a stub. Implement with Playwright after "
            "setting the delivery pincode, then return ScrapeResult objects."
        )
