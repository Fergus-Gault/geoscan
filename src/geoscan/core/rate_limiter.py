import threading
import time
from collections import deque

from .config import Settings


class RateLimiter:
    def __init__(self, settings: Settings = None, max_calls: int = 10000, period: float = 60.0):
        self.settings = settings if settings is not None else Settings()
        self.max_calls = max_calls
        self.period = period
        self._timestamps: deque = deque()

    def acquire(self):
        with threading.Lock():
            now = time.monotonic()
            cutoff = now - self.period
            while self._timestamps and self._timestamps[0] < cutoff:
                self._timestamps.popleft()
            if len(self._timestamps) >= self.max_calls:
                sleep_for = self.period - (now - self._timestamps[0])
                if sleep_for > 0:
                    time.sleep(sleep_for)
                now = time.monotonic()
                cutoff = now - self.period
                while self._timestamps and self._timestamps[0] < cutoff:
                    self._timestamps.popleft()

            self._timestamps.append(time.monotonic())
