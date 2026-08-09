from datetime import date
from decimal import Decimal

from coupons import apply_coupon, find_coupon
from models import Coupon


def coupon():
    return Coupon(
        "SAVE10",
        Decimal("10"),
        date(2030, 12, 31),
    )


def test_coupon_code_is_case_insensitive():
    found = find_coupon(
        [coupon()],
        "save10",
        date(2029, 1, 1),
    )
    assert found is not None
    assert found.code == "SAVE10"


def test_coupon_discount():
    found = coupon()
    assert apply_coupon(
        Decimal("100.00"),
        found,
    ) == Decimal("90.00")


def test_expired_coupon_is_not_applied():
    found = find_coupon(
        [coupon()],
        "SAVE10",
        date(2031, 1, 1),
    )
    assert found is None
