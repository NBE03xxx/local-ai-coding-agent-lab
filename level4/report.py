def order_summary(order):
    return {
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "status": order.status,
        "subtotal": order.subtotal,
        "discount": order.discount,
        "total": order.total,
        "payment_status": order.payment_status,
    }
