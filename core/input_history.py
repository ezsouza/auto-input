"""Short, bounded history of successful input dispatches for the run monitor."""
from collections import deque
from threading import Lock
import time


class InputHistory:
    STEP_MS = 100
    BINS = 48

    def __init__(self):
        self._events = deque(maxlen=1024)
        self._lock = Lock()

    def reset(self):
        with self._lock:
            self._events.clear()

    def record(self, amount=1):
        with self._lock:
            self._events.append((time.monotonic(), amount))

    def last_second(self):
        cutoff = time.monotonic() - 1
        with self._lock:
            total = 0
            for when, amount in reversed(self._events):
                if when <= cutoff:
                    break
                total += amount
            return total

    def bins(self, end_tick):
        start_tick = end_tick - self.BINS + 1
        bins = [0] * self.BINS
        with self._lock:
            for when, amount in reversed(self._events):
                index = int(when * 1000 / self.STEP_MS) - start_tick
                if index < 0:
                    break
                if index < self.BINS:
                    bins[index] += amount
        return bins
