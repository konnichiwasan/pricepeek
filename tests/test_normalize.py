import math

import pytest

from pricepeek.models import Product, normalized_price, unit_family, UnitError


def test_per_kg_from_grams():
    price, label = normalized_price(550, 200, "g")
    assert label == "kg"
    assert math.isclose(price, 2750.0)


def test_per_kg_from_kg_is_identity():
    price, label = normalized_price(1250, 1, "kg")
    assert (round(price), label) == (1250, "kg")


def test_500g_pack_more_expensive_per_kg_than_1kg():
    half = normalized_price(849, 500, "g")[0]    # Godka 500 g
    full = normalized_price(1299, 1, "kg")[0]    # Godka 1 kg
    assert half > full  # smaller packs cost more per kg


def test_volume_normalizes_to_litre():
    price, label = normalized_price(120, 500, "ml")
    assert label == "L"
    assert math.isclose(price, 240.0)


def test_unit_family_lookup():
    assert unit_family("KG") == "weight"
    assert unit_family("ml") == "volume"
    assert unit_family("piece") == "count"


def test_unknown_unit_raises():
    with pytest.raises(UnitError):
        unit_family("furlong")


def test_zero_quantity_raises():
    with pytest.raises(ValueError):
        normalized_price(100, 0, "g")


def test_product_computes_per_unit():
    p = Product("Urban Platter", "Fine Almond Flour", "blanched", 1, "kg", 1250)
    assert round(p.per_unit_price) == 1250
    assert p.per_unit_label == "kg"
    assert "Urban Platter" in p.label and "1 kg" in p.label
