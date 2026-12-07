import threading
import unittest
from unittest.mock import Mock

from core.auto_clicker import AutoClicker


class ClickBatchTests(unittest.TestCase):
    def setUp(self):
        self.windows = Mock()
        self.windows.input_pause.return_value = None
        self.clicker = AutoClicker(self.windows)
        self.clicker._send_click = Mock()
        self.addCleanup(self.clicker.stop)

    def test_two_ten_click_batches(self):
        delays = []

        def record_delay(seconds, *args, **kwargs):
            delays.append(seconds)
            if delays.count(10) == 2:
                self.clicker._stop_event.set()

        self.clicker.control.delay = record_delay
        self.clicker.start(0.1, "left", "single", 10, batch_pause=10)
        self.clicker.click_thread.join(1)
        self.assertFalse(self.clicker.is_clicking)
        self.assertEqual(self.clicker._send_click.call_count, 20)
        self.assertEqual(delays, ([0.1] * 9 + [10]) * 2)

    def test_one_batch_counts_only_clicks_sent(self):
        self.windows.input_pause.side_effect = ["waiting_focus", "waiting_focus", None, "waiting_focus", None]
        self.clicker.control.delay = Mock()
        self.clicker.start(.05, "right", "double", 2)
        self.clicker.click_thread.join(1)
        self.assertFalse(self.clicker.is_clicking)
        self.assertEqual(self.clicker._send_click.call_count, 2)
        self.assertEqual(self.clicker._send_click.call_args.args[-1], 2)
        self.assertEqual(self.clicker.control.delay.call_count, 3)

    def test_stop_during_pause_and_restart(self):
        waiting = threading.Event()
        wait = self.clicker.control.delay

        def wait_for_pause(seconds, *args):
            waiting.set()
            return wait(seconds, *args)

        self.clicker.control.delay = wait_for_pause
        self.clicker.start(1, "left", "single", 1, batch_pause=10)
        self.assertTrue(waiting.wait(1))
        self.assertFalse(self.clicker.start(1, "left", "single", 1))
        self.clicker.stop()
        self.assertFalse(self.clicker.is_clicking)
        self.assertTrue(self.clicker.start(1, "left", "single", 1))
        self.clicker.click_thread.join(1)
        self.assertEqual(self.clicker._send_click.call_count, 2)
