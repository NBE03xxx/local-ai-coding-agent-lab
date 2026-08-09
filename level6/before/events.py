from threading import RLock


class EventProcessor:
    def __init__(self, points, ledger):
        self.points = points
        self.ledger = ledger
        self._processed = set()
        self._lock = RLock()

    def process(self, event):
        with self._lock:
            if event["event_id"] in self._processed:
                return False

            if event["event_type"] == "order.paid":
                self.points.award(
                    event["payload"]["customer_id"],
                    event["order_id"],
                    event["payload"]["amount"],
                )
                self.ledger.record(
                    event["event_id"],
                    event["order_id"],
                    "sale",
                    event["payload"]["amount"],
                )

            elif event["event_type"] == "order.refunded":
                self.points.reverse(
                    event["payload"]["customer_id"],
                    event["order_id"],
                )
                self.ledger.record(
                    event["event_id"],
                    event["order_id"],
                    "refund",
                    event["payload"]["amount"],
                )

            self._processed.add(event["event_id"])
            return True
