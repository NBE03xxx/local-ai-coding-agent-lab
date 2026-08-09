from threading import RLock


class PriceCache:
    def __init__(self):
        self._values = {}
        self._lock = RLock()

    def get(self, key):
        with self._lock:
            return self._values.get(key)

    def set(self, key, value):
        with self._lock:
            self._values[key] = value

    def invalidate(self, key):
        with self._lock:
            self._values.pop(key, None)


class CustomerCache:
    def __init__(self):
        self._values = {}
        self._lock = RLock()

    def get(self, key):
        with self._lock:
            return self._values.get(key)

    def set(self, key, value):
        with self._lock:
            self._values[key] = dict(value)

    def invalidate(self, key):
        with self._lock:
            self._values.pop(key, None)
