from threading import RLock
from config import POINT_RATE


class PointsLedger:
    def __init__(self):
        self._balances = {}
        self._awards = {}
        self._reversals = {}
        self._lock = RLock()

    def balance(self, customer_id):
        with self._lock:
            return self._balances.get(customer_id, 0)

    def award(self, customer_id, order_id, amount):
        with self._lock:
            if order_id in self._awards:
                return self._awards[order_id]

            points = amount * POINT_RATE
            self._balances[customer_id] = (
                self._balances.get(customer_id, 0) + points
            )
            self._awards[order_id] = points
            return points

    def reverse(self, customer_id, order_id):
        with self._lock:
            if order_id in self._reversals:
                return False

            points = self._awards.get(order_id)
            if points is None:
                return False

            self._balances[customer_id] = (
                self._balances.get(customer_id, 0) - points
            )
            self._reversals[order_id] = points
            return True
