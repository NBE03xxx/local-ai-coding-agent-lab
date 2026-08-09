from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def percentage(value: Decimal, rate: Decimal) -> Decimal:
    return money(value * rate / Decimal("100"))
