from decimal import Decimal
from threading import RLock
import uuid


class PaymentError(Exception):
    pass


class PaymentGateway:
    def __init__(self):
        self._payments = {}
        self._lock = RLock()
        self.fail_next = False
        self.fail_after_charge = False

    def charge(self, order_id, amount: Decimal):
        with self._lock:
            if order_id in self._payments:
                return self._payments[order_id]

            if self.fail_next:
                self.fail_next = False
                raise PaymentError("payment failed")

            payment = {
                "payment_id": str(uuid.uuid4()),
                "order_id": order_id,
                "amount": amount,
                "refunded": False,
            }

            self._payments[order_id] = payment

            if self.fail_after_charge:
                self.fail_after_charge = False
                raise PaymentError("response lost")

            return payment

    def refund(self, order_id):
        with self._lock:
            payment = self._payments.get(order_id)
            if payment is None:
                raise PaymentError("payment not found")

            if payment["refunded"]:
                return payment["refund_id"]

            refund_id = str(uuid.uuid4())
            payment["refunded"] = True
            payment["refund_id"] = refund_id
            return refund_id
