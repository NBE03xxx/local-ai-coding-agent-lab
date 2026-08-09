from threading import RLock
import uuid


class Outbox:
    def __init__(self):
        self._events = {}
        self._lock = RLock()

    def add(self, event_type, order_id, payload):
        with self._lock:
            event_id = str(uuid.uuid4())
            event = {
                "event_id": event_id,
                "event_type": event_type,
                "order_id": order_id,
                "payload": dict(payload),
                "published": False,
            }
            self._events[event_id] = event
            return event

    def pending(self):
        with self._lock:
            return [e for e in self._events.values() if not e["published"]]

    def mark_published(self, event_id):
        with self._lock:
            if event_id in self._events:
                self._events[event_id]["published"] = True

    def all(self):
        with self._lock:
            return list(self._events.values())
