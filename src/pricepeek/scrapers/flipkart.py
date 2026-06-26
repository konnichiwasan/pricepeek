"""Flipkart scraper STUB.

Flipkart search results are partly server-rendered but obfuscated (hashed CSS
class names that change), and listings mix first-party and third-party sellers
at very different prices. Prefer a headless browser and de-duplicate by seller.
"""
from __future__ import annotations

from typing import List

from .base import BaseScraper, ScrapeResult, ScraperNotImplemented


class FlipkartScraper(BaseScraper):
    platform = "Flipkart"
    SEARCH_URL = "https://www.flipkart.com/search?q={query}"

    def search(self, query: str, max_results: int = 20) -> List[ScrapeResult]:
        # TODO: fetch/render the search page, parse product cards, and capture
        # BOTH the selling price and seller name (a 1 kg pack can be Rs.1250 from
        # the brand store and Rs.2000 from a reseller -- keep them separate).
        raise ScraperNotImplemented(
            "FlipkartScraper.search() is a stub. Implement parsing of Flipkart "
            "search cards (price + seller), then return ScrapeResult objects."
        )
