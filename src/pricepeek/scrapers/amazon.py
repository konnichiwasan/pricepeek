"""Amazon.in scraper STUB.

Amazon renders price in the DOM but gates bots aggressively (rotating layouts,
CAPTCHAs, "add to cart to see price"). A real implementation typically needs a
headless browser (Playwright) and/or the official Product Advertising API.
"""
from __future__ import annotations

from typing import List

from .base import BaseScraper, ScrapeResult, ScraperNotImplemented


class AmazonScraper(BaseScraper):
    platform = "Amazon"
    SEARCH_URL = "https://www.amazon.in/s?k={query}"

    def search(self, query: str, max_results: int = 20) -> List[ScrapeResult]:
        # TODO: render https://www.amazon.in/s?k=<query> with a headless browser,
        # parse each result card for title, pack size, price, ASIN/url, stock.
        # Map pack size -> (pack_qty, pack_unit) and brand/grade -> fields below.
        raise ScraperNotImplemented(
            "AmazonScraper.search() is a stub. Implement with Playwright or the "
            "Amazon Product Advertising API, then return ScrapeResult objects."
        )
