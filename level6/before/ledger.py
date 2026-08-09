from threading import RLock
import uuid


class Ledger:
    def __init__(self):
        self._entries = []
        self._event_ids = set()
        self._lock = RLock()

    def record(self, event_id, order_id, kind, amount):
        with self._lock:
            if event_id in self._event_ids:
                return False

            self._event_ids.add(event_id)
            self._entries.append({
                "entry_id": str(uuid.uuid4()),
                "event_id": event_id,
                "order_id": order_id,
                "kind": kind,
                "amount": amount,
            })
            return True

    def total(self, kind):
        with self._lock:
            return sum(
                (e["amount"] for e in self._entries if e["kind"] == kind),
                0,
            )

    def all(self):
        with self._lock:
            return list(self._entries)
