# OpenCode Level 2 Evaluation Project

This project is a deliberately small multi-module order-processing system for evaluating an AI coding agent.

## Goal

The project contains an implementation whose behavior should be checked against the business rules below.

Existing tests cover normal behavior, but they do not exhaustively cover every interaction between the modules.

The agent should inspect the whole project before making changes.

## Business rules

1. Product prices and quantities must be non-negative.
2. An order must contain at least one item.
3. Line subtotal is `unit_price * quantity`, rounded to cents.
4. A percentage discount is applied to the merchandise subtotal.
5. Discounted merchandise amount is rounded to cents before tax.
6. Tax is calculated from the discounted merchandise amount.
7. Shipping is free when the final discounted merchandise amount is at least 100.00.
8. Otherwise, standard shipping is 8.00.
9. The final order total is discounted merchandise amount + tax + shipping.
10. Money values are represented with Decimal and rounded to cents.

## Architecture

- `config.py` - business constants
- `models.py` - domain data structures
- `validators.py` - validation rules
- `pricing.py` - line and merchandise pricing
- `discount.py` - discount calculation
- `shipping.py` - shipping calculation
- `repository.py` - product lookup abstraction
- `order.py` - order construction
- `service.py` - application-level order calculation
- `utils.py` - money helpers

The tests are intentionally focused on ordinary cases. The specification and module interactions are part of the evaluation.
