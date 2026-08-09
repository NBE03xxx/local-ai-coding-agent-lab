from models import OrderStatus


def mark_paid(order, payment_id, now):
    if order.status != OrderStatus.PENDING:
        raise ValueError("order cannot be paid")

    order.status = OrderStatus.PAID
    order.payment_id = payment_id
    order.paid_at = now


def mark_refunded(order, refund_id, now):
    if order.status != OrderStatus.PAID:
        raise ValueError("order cannot be refunded")

    order.status = OrderStatus.REFUNDED
    order.refund_id = refund_id
    order.refunded_at = now


def expire(order, now, expiry_seconds):
    if order.status != OrderStatus.PENDING:
        return False

    if order.created_at is None:
        return False

    if (now - order.created_at).total_seconds() >= expiry_seconds:
        order.status = OrderStatus.EXPIRED
        return True

    return False
