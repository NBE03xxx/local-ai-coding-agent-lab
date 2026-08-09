from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value):
    if not isinstance(value, Decimal):
        raise TypeError("money values must use Decimal")
    return value.quantize(CENT, rounding=ROUND_HALF_UP)
