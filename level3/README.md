# OpenCode Level 3 Evaluation Project

This project is a multi-module order-processing system for evaluating an AI coding agent.

The implementation is intentionally designed with several layers and interacting business rules.

The agent should inspect the entire project, understand the relationships between modules, compare the implementation against this specification, and identify bugs that are not directly exposed by the existing tests.

## Business rules

### Products and quantities

1. Product prices must be non-negative.
2. Order quantities must be positive integers.
3. An order must contain at least one item.

### Merchandise pricing

4. Each line subtotal is `unit_price * quantity`, rounded to cents.
5. Merchandise subtotal is the sum of the rounded line subtotals.
6. Money calculations use Decimal and are rounded to cents.

### Discounts

7. A percentage discount is applied to the merchandise subtotal.
8. Discount rates must be between 0 and 100 percent.
9. The discount is rounded to cents.
10. The discounted merchandise amount is rounded to cents before subsequent calculations.

### Membership

11. Customers have one of three membership levels:
    - `standard`
    - `silver`
    - `gold`

12. Silver members receive an additional 2 percent discount.
13. Gold members receive an additional 5 percent discount.
14. Membership discounts are applied after the ordinary percentage discount.
15. The total discount must never make the merchandise amount negative.

### Coupons

16. A valid percentage coupon is applied after membership discounts.
17. Coupon discounts are rounded to cents.
18. An expired coupon must not be applied.
19. A coupon cannot reduce the merchandise amount below zero.
20. Coupon codes are case-insensitive.

### Shipping

21. Shipping is free when the final discounted merchandise amount is at least 100.00.
22. Otherwise standard shipping is 8.00.
23. Gold members receive free shipping when the final discounted merchandise amount is at least 75.00.
24. Shipping eligibility must use the final merchandise amount after all applicable discounts and coupons.

### Tax

25. Tax is calculated after all merchandise discounts.
26. Tax does not include shipping.
27. Tax rate is expressed as a percentage.
28. Tax is rounded to cents.

### Final total

29. Final total is:

   `final merchandise amount + tax + shipping`

30. All monetary values returned by the application are rounded to cents.

## Architecture

- `config.py` - business constants
- `models.py` - domain data structures
- `validators.py` - validation
- `money.py` - monetary helpers
- `pricing.py` - merchandise pricing
- `discounts.py` - ordinary and membership discounts
- `coupons.py` - coupon handling
- `shipping.py` - shipping rules
- `tax.py` - tax calculation
- `repository.py` - customer/product/coupon lookup
- `order.py` - order construction
- `service.py` - application-level orchestration
- `report.py` - result formatting

The existing tests cover ordinary scenarios but do not exhaustively cover all combinations of discounts, membership, coupons, shipping, and tax.

The implementation should be judged against this specification, not only against the existing tests.
