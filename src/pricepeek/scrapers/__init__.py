"""Scraper scaffold (OPTIONAL, FRAGILE).

WARNING
-------
Amazon, Flipkart, and the quick-commerce apps (Blinkit, Zepto, Swiggy
Instamart) actively defend against automated scraping:

  * heavy client-side rendering (prices are injected by JavaScript, so a plain
    HTTP GET returns an empty shell);
  * bot detection, rate limiting, and CAPTCHAs;
  * quick-commerce prices/stock are *location-bound* to a delivery pincode;
  * HTML structure changes without notice, breaking selectors.

These classes are intentionally LEFT AS STUBS. They show where to plug logic in
and return data in the shape the rest of the package expects. They do not ship a
working scraper. Treat this as a starting point, respect each site's Terms of
Service and robots.txt, and prefer official APIs or a manually maintained CSV
(see data/almond_flour.csv) for anything you depend on.
"""
from .base import BaseScraper, ScrapeResult, ScraperNotImplemented

__all__ = ["BaseScraper", "ScrapeResult", "ScraperNotImplemented"]
