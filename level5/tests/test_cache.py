from decimal import Decimal

from cache import ProductPriceCache


def test_cache():
    cache = ProductPriceCache()

    cache.set("A", Decimal("10.00"))

    assert cache.get("A") == Decimal("10.00")

    cache.invalidate("A")

    assert cache.get("A") is None
