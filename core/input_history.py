"""Short, bounded history of successful input dispatches for the run monitor."""
from collections import deque
from threading import Lock
import time


class InputHistory:
    STEP_MS = 100
    BINS = 48
    PAUSES = frozenset(("studio_protected", "batch_wait", "waiting_focus", "waiting_point",
                        "waiting_release", "cursor_moved", "send_failed", "user_paused"))

    def __init__(self):
        self._events = deque(maxlen=1024)
        self._transitions = deque(maxlen=1024)
        self._lock = Lock()
        self.state = "idle"
        self.interval = self.batch_pause = self.last_gap = None
        self._batch_elapsed = 0
        self.last_pause = None

    def reset(self, interval=None, batch_pause=None):
        with self._lock:
            self._events.clear()
            self._transitions.clear()
            self.state = "idle"
            self.interval, self.batch_pause, self.last_gap = interval, batch_pause, None
            self._batch_elapsed = 0
            self.last_pause = None

    def set_state(self, state):
        with self._lock:
            if state != self.state:
                now = time.monotonic()
                if self.state in self.PAUSES:
                    self.last_pause = now - self._transitions[-1][0]
                    if self.state == "batch_wait":
                        self.last_pause += self._batch_elapsed
                if state == "user_paused" and self.state == "batch_wait":
                    self._batch_elapsed += now - self._transitions[-1][0]
                elif state == "batch_wait" and self.state != "user_paused":
                    self._batch_elapsed = 0
                self._transitions.append((now, state))
                self.state = state

    def record(self, amount=1):
        with self._lock:
            now = time.monotonic()
            if self._events:
                self.last_gap = now - self._events[-1][0]
            self._events.append((now, amount))

    def timing(self, now):
        with self._lock:
            pauses = [False] * self.BINS
            start = int(now * 1000 / self.STEP_MS) - self.BINS + 1
            end = self.BINS
            for when, state in reversed(self._transitions):
                index = max(0, min(end, int(when * 1000 / self.STEP_MS) - start))
                if state in self.PAUSES:
                    pauses[index:end] = [True] * (end - index)
                end = index
                if not end:
                    break
            elapsed = (max(0, now - self._transitions[-1][0])
                       if self.state in self.PAUSES and self._transitions else None)
            if self.state == "batch_wait":
                elapsed = min(self.batch_pause, elapsed + self._batch_elapsed)
            return {"interval": self.interval, "lastGap": self.last_gap, "pausedFor": elapsed,
                    "lastPause": self.last_pause, "batchPause": self.batch_pause, "pauses": pauses}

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
