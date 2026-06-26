from pathlib import Path

from pricepeek.compare import (
    cheapest,
    export_csv,
    format_table,
    group_by_grade,
    load_csv,
    rank,
)

DATA = Path(__file__).resolve().parents[1] / "data" / "almond_flour.csv"


def test_example_data_loads():
    products = load_csv(DATA)
    assert len(products) >= 8
    assert {p.grade for p in products} == {"blanched", "natural"}


def test_rank_is_cheapest_first():
    products = load_csv(DATA)
    ranked = rank(products)
    per_unit = [p.per_unit_price for p in ranked]
    assert per_unit == sorted(per_unit)


def test_cheapest_natural_is_urban_platter_1kg():
    products = load_csv(DATA)
    best = cheapest(products, grade="natural")
    assert best is not None
    assert best.brand == "Urban Platter"
    assert round(best.per_unit_price) == 900


def test_grade_filter():
    products = load_csv(DATA)
    blanched = rank(products, grade="blanched")
    assert blanched and all(p.grade == "blanched" for p in blanched)


def test_group_by_grade_keys():
    groups = group_by_grade(load_csv(DATA))
    assert set(groups) == {"blanched", "natural"}


def test_format_table_smoke():
    out = format_table(load_csv(DATA), top=3)
    assert "Per unit" in out and "/kg" in out


def test_export_csv(tmp_path):
    out = export_csv(load_csv(DATA), tmp_path / "ranked.csv")
    text = out.read_text(encoding="utf-8")
    assert "per_unit_price" in text
    assert out.exists()
