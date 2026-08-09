from decimal import Decimal, ROUND_HALF_UP

from config import CENT


def money(value: Decimal) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def percentage(value: Decimal, rate: Decimal) -> Decimal:
    return money(value * rate / Decimal("100"))
