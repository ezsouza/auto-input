import unittest
from unittest.mock import Mock, patch
import win32con

from core.window_manager import WindowTarget
from core.input_history import InputHistory
from desktop.api import DesktopAPI


class RunMonitorTests(unittest.TestCase):
    def setUp(self):
        self.api = DesktopAPI()
        self.addCleanup(self.api.stop, "all")
        self.mouse = self.api._mouse
        self.mouse.mouse_controller = Mock()

    def test_double_clicks_single_finished_batch_and_next_run(self):
        self.mouse.start(.01, "left", "double", 3)
        self.mouse.click_thread.join(1)
        result = self.api._monitor.snapshot()
        self.assertEqual((result["clicks"], result["batches"], result["rate"]), (6, 1, 6))
        self.assertEqual(result["mouse"]["state"], "stopped")
        self.mouse.start(.01, "left", "single", 1)
        self.mouse.click_thread.join(1)
        self.assertEqual(self.mouse.metrics()["clicks"], 1)

    def test_frequency_decays_while_stopped(self):
        with patch("core.auto_clicker.time.monotonic", side_effect=[1, 1.05, 2.01]):
            self.mouse._sent(2)
            self.mouse._sent()
            self.assertEqual(self.mouse.metrics(), {"clicks": 3, "batches": 0, "rate": 1})

    def test_paused_target_does_not_count_or_consume_captured_key(self):
        self.api._wm.get_window_hwnd = Mock(return_value=123)
        self.api._wm.is_window_active = Mock(return_value=False)
        self.mouse.start(.05, "left", "single", 1, WindowTarget(123, 5, "Editor", "edit.exe"))
        self.api._captured = "f4"
        snapshot = self.api._monitor.snapshot()
        self.assertEqual(snapshot["mouse"], {"state": "waiting_focus", "armed": True, "target": "Editor"})
        self.assertEqual(snapshot["clicks"], 0)
        self.assertEqual(self.api.status()["key"], "f4")
        self.api._wm.get_window_hwnd.return_value = None
        self.mouse.click_thread.join(1)
        self.assertEqual(self.api._monitor.snapshot()["mouse"]["state"], "target_missing")

    def test_keyboard_retries_and_counts_only_complete_sequences(self):
        keys = self.api._keyboard
        keys._press_key_default = Mock(side_effect=[False, True, True])
        keys.set_keys_sequence(["a", "b"])
        keys.start(.01, 1)
        keys.keyboard_thread.join(1)
        self.assertEqual(self.api._monitor.snapshot()["sequences"], 1)
        self.assertEqual(keys._press_key_default.call_count, 3)
        self.assertEqual(sum(self.api._monitor.snapshot()["pulse"]["keyboard"]), 2)

    def test_history_tracks_only_the_visible_time_window(self):
        history = InputHistory()
        with patch("core.input_history.time.monotonic", side_effect=[9, 10.02, 10.08, 14.74]):
            for amount in (8, 1, 2, 1):
                history.record(amount)
        samples = history.bins(147)
        self.assertEqual((samples[0], samples[-1], sum(samples)), (3, 1, 4))
        self.assertFalse(any(history.bins(200)))
        history.reset()
        self.assertFalse(any(history.bins(147)))

    def test_monitor_follows_minimize_and_restore(self):
        monitor = self.api._monitor
        monitor._hwnd = 11
        monitor._main_hwnd = 12
        engine = self.api._keyboard
        engine.is_running = True
        try:
            with patch("desktop.monitor.win32gui") as gui:
                gui.IsWindowVisible.return_value = False
                gui.IsIconic.return_value = False
                monitor._sync_visibility()
                gui.ShowWindow.assert_not_called()
                gui.IsIconic.return_value = True
                monitor._sync_visibility()
                gui.ShowWindow.assert_called_once_with(11, win32con.SW_SHOWNOACTIVATE)
                gui.IsWindowVisible.return_value = True
                gui.IsIconic.return_value = False
                monitor._sync_visibility()
                gui.ShowWindow.assert_called_with(11, win32con.SW_HIDE)
        finally:
            engine.is_running = False
