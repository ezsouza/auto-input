"""Pause a worker between inputs, preserving its position and pending delay."""
import threading
import time


class RunControl:
    def __init__(self, history, stop):
        self.history = history
        self.stop = stop
        self.paused = threading.Event()

    def checkpoint(self, release=None):
        if self.paused.is_set():
            previous = self.history.state
            if release:
                release()
            self.history.set_state("user_paused")
            while self.paused.is_set() and not self.stop.wait(.025):
                pass
            if not self.stop.is_set():
                self.history.set_state(previous)
        return not self.stop.is_set()

    def delay(self, seconds, observe=None, release=None):
        while seconds > 0 and self.checkpoint(release):
            started = time.monotonic()
            if self.stop.wait(min(seconds, .05)):
                return
            seconds -= time.monotonic() - started
            if observe and not self.paused.is_set():
                observe()
