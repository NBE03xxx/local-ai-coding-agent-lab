# Level 4 Order Processing Evaluation Project

This project simulates a small order-processing system with:

- Product catalog
- Inventory management
- Customer accounts
- Discount calculation
- Coupon handling
- Order processing
- Inventory reservation
- Cache
- Payment processing
- Order cancellation
- Concurrent order handling

The implementation intentionally contains several subtle bugs.

## Business Rules

1. Product prices must be non-negative.
2. Inventory quantities must never become negative.
3. An order must contain at least one item.
4. All requested quantities must be available before an order is accepted.
5. Inventory must be reserved when an order is successfully created.
6. If payment fails, the inventory reservation must be rolled back.
7. If order creation fails for any reason, inventory must be restored.
8. Cancelling an order must restore its reserved inventory exactly once.
9. An order may not be cancelled twice.
10. A completed order may not be cancelled.
11. Product prices are cached for performance.
12. Updating a product price must invalidate its cached price.
13. A cached product price must never survive a price update.
14. Discount calculations must use the current product price.
15. Coupon codes are case-insensitive.
16. Expired coupons must not be applied.
17. The final order total must be calculated from the prices used when the order was created.
18. Inventory operations must be safe when multiple orders are processed concurrently.
19. Two concurrent orders must never reserve the same inventory unit.
20. Failed concurrent orders must not consume inventory.
21. Order IDs must be unique.
22. Cancelling one order must never modify another order.
23. Payment failure must leave the system in a consistent state.
24. Repeated reads of the same product should use the cache when possible.
25. Cache contents must remain consistent with the product repository.
26. Monetary values use Decimal and are rounded to cents.
27. The system must not expose partially-created orders.
28. A successful order must contain:
   - subtotal
   - discount
   - total
   - payment status
   - reserved inventory
29. Order processing must be atomic from the caller's perspective.
30. The implementation should remain correct under concurrent order creation and cancellation.
