import pytest
from calculator import calculate_total, calculate_multiple


def test_calculate_total():
    assert calculate_total(1000, 2, 0.1) == 2200


def test_calculate_total_no_tax():
    assert calculate_total(100, 5, 0) == 500


def test_calculate_total_zero_quantity():
    assert calculate_total(100, 0, 0.1) == 0


def test_calculate_total_zero_price():
    assert calculate_total(0, 5, 0.1) == 0


def test_calculate_total_floating_point():
    assert calculate_total(10, 3, 0.1) == 33.0


def test_calculate_total_full_tax():
    assert calculate_total(100, 1, 1) == 200


def test_negative_price_raises():
    with pytest.raises(ValueError):
        calculate_total(-10, 2, 0.1)


def test_negative_quantity_raises():
    with pytest.raises(ValueError):
        calculate_total(10, -2, 0.1)


def test_tax_rate_too_high_raises():
    with pytest.raises(ValueError):
        calculate_total(10, 2, 1.5)


def test_tax_rate_negative_raises():
    with pytest.raises(ValueError):
        calculate_total(10, 2, -0.1)


# ——— calculate_multiple tests ———

def test_calculate_multiple_basic():
    items = [
        {"name": "Apple", "price": 100, "quantity": 3},
        {"name": "Banana", "price": 50, "quantity": 5},
    ]
    result = calculate_multiple(items, 0.1)
    assert result["items"][0]["total_with_tax"] == 330
    assert result["items"][1]["total_with_tax"] == 275
    assert result["grand_total"] == 605


def test_calculate_multiple_zero_items():
    result = calculate_multiple([], 0.1)
    assert result["items"] == []
    assert result["grand_total"] == 0


def test_calculate_multiple_no_tax():
    items = [
        {"name": "A", "price": 200, "quantity": 1},
    ]
    result = calculate_multiple(items, 0)
    assert result["items"][0]["total_with_tax"] == 200
    assert result["grand_total"] == 200


def test_calculate_multiple_subtotal():
    items = [
        {"name": "X", "price": 100, "quantity": 4},
    ]
    result = calculate_multiple(items, 0.1)
    assert result["items"][0]["subtotal"] == 400


def test_calculate_multiple_name_missing():
    items = [
        {"price": 50, "quantity": 2},
    ]
    result = calculate_multiple(items, 0)
    assert result["items"][0]["name"] == ""


def test_calculate_multiple_tax_rate_invalid_high():
    with pytest.raises(ValueError):
        calculate_multiple([{"price": 10, "quantity": 1}], 1.5)


def test_calculate_multiple_tax_rate_invalid_negative():
    with pytest.raises(ValueError):
        calculate_multiple([{"price": 10, "quantity": 1}], -0.1)


def test_calculate_total_float_quantity():
    assert calculate_total(100, 2.5, 0.1) == 275.0


def test_calculate_multiple_float_quantity():
    items = [
        {"name": "A", "price": 100, "quantity": 2.9},
    ]
    result = calculate_multiple(items, 0.1)
    assert result["items"][0]["subtotal"] == 200
    assert result["grand_total"] == round(100 * int(2.9) * 1.1, 2)


def test_calculate_multiple_grand_total_precision():
    items = [
        {"name": "A", "price": 33.33, "quantity": 3},
        {"name": "B", "price": 66.67, "quantity": 2},
    ]
    result = calculate_multiple(items, 0.08)
    expected = round(
        round(33.33 * 3 * 1.08, 2) + round(66.67 * 2 * 1.08, 2), 2
    )
    assert result["grand_total"] == expected
