from decimal import Decimal

from money import money


def calculate_tax(
    merchandise_amount: Decimal,
    tax_rate: Decimal,
) -> Decimal:
    if not (Decimal("0") <= tax_rate <= Decimal("100")):
        raise ValueError("tax rate must be between 0 and 100")

    return money(
        merchandise_amount * tax_rate / Decimal("100")
    )
