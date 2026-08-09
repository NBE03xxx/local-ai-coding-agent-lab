from decimal import Decimal


class TemporaryPaymentError(Exception):
    pass


class PermanentPaymentError(Exception):
    pass


class PaymentGateway:
    def __init__(self):
        self.attempts = {}
        self.charges = {}

    def charge(self, order_id, amount):
        self.attempts[order_id] = self.attempts.get(order_id, 0) + 1

        if order_id in self.charges:
            return self.charges[order_id]

        self.charges[order_id] = amount
        return amount
