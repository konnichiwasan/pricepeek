# pricepeek

![tests](https://github.com/konnichiwasan/pricepeek/actions/workflows/tests.yml/badge.svg)

> Normalize grocery prices to a common per-unit basis (₹/kg, /L, /piece) and rank sellers cheapest-first — a small, dependency-free Python CLI.

Compare grocery prices **fairly**. Sticker prices lie — a 200 g pouch at
Rs.550 looks cheaper than a 1 kg pack at Rs.1,250 until you do the math. This
tool normalizes every listing to a common per-unit basis (**Rs./kg**, **Rs./L**,
or **Rs./piece**), keeps grades separate (e.g. *blanched* vs *natural* almond
flour), and ranks sellers cheapest-first.

Born out of an almond-flour hunt across Amazon, Flipkart, Blinkit, Zepto,
Swiggy Instamart and brand sites — that comparison ships as the example dataset.

## Why

- **Per-unit, not per-pack.** The biggest saving lever is usually pack size, not brand.
- **Grade-aware.** Don't compare skin-on natural flour against fine blanched flour.
- **Seller-aware.** The *same* product can be Rs.1,250/kg from a brand store and Rs.2,000/kg from a marketplace reseller.
- **Zero-dependency core.** The CLI runs on the Python standard library alone.

## Install

```bash
git clone <your-repo-url> pricepeek
cd pricepeek
pip install -e .            # installs the `pricepeek` command
```

No install needed to just try it:

```bash
PYTHONPATH=src python -m pricepeek.cli data/almond_flour.csv
```

## Usage

```bash
pricepeek data/almond_flour.csv                 # one ranked table
pricepeek data/almond_flour.csv --by-grade      # split by grade
pricepeek data/almond_flour.csv --grade blanched --in-stock
pricepeek data/almond_flour.csv --top 5 --export out/ranked.csv
```

Example output (almond flour, India, Jun 2026):

```
=== BLANCHED ===
#  Listing                                       Grade     Price      Per unit       Platform    Stock
-  --------------------------------------------  --------  ---------  -------------  ----------  -----
1  Urban Platter Fine California Almond Flour (1 kg)  blanched  Rs.1,250   Rs.1,250/kg    Brand Site  yes
2  Godka Blanched Almond Flour (1 kg)            blanched  Rs.1,299   Rs.1,299/kg    Flipkart    yes
3  Nuts For Us Almond Flour (400 g)              blanched  Rs.535     Rs.1,337/kg    Blinkit     yes
...
```

(Run it to see the live, full table — the snippet above is trimmed.)

## Input format

A CSV with these columns (extra columns are ignored; header is case-insensitive):

| column | required | example |
|---|---|---|
| `brand` | yes | Urban Platter |
| `product` | yes | Fine California Almond Flour |
| `grade` | yes | blanched |
| `pack_qty` | yes | 1 |
| `pack_unit` | yes | kg |
| `price_inr` | yes | 1250 |
| `platform` | no | Flipkart |
| `seller` | no | Godka |
| `in_stock` | no | yes |
| `date_checked` | no | 2026-06-26 |
| `url` | no | https://… |

Supported units: weight (`mg`,`g`,`kg`), volume (`ml`,`l`), count (`piece`,`unit`).
Add more in `src/pricepeek/models.py`.

## Use as a library

```python
from pricepeek import load_csv, rank
products = load_csv("data/almond_flour.csv")
for p in rank(products, grade="blanched", in_stock_only=True):
    print(p.label, f"Rs.{p.per_unit_price:,.0f}/{p.per_unit_label}")
```

## Scrapers (optional, fragile)

`src/pricepeek/scrapers/` contains **stubs** for Amazon, Flipkart, and
Blinkit. They are intentionally not functional. Amazon/Flipkart/quick-commerce
sites are JavaScript-rendered, bot-protected, and (for quick-commerce)
pincode-bound. Implementing them reliably needs a headless browser (Playwright)
and ongoing maintenance, and you should respect each site's Terms of Service and
`robots.txt`. For anything you depend on, prefer official APIs or a manually
maintained CSV like `data/almond_flour.csv`.

```bash
pip install -e ".[scrapers]"   # installs requests + beautifulsoup4 + lxml
```

## Develop / test

```bash
pip install -e ".[dev]"
pytest -q
```

## Roadmap

- Multi-currency display
- Cost-per-100g-protein normalization (for protein-dense foods)
- Optional `tabulate`/`rich` pretty output
- A worked Playwright reference scraper for one platform

## Disclaimer

Example prices are point-in-time snapshots (Jun 2026) for demonstration and will
drift. This project does not scrape any site out of the box. Respect platform
Terms of Service.

## License

MIT — see [LICENSE](LICENSE).
