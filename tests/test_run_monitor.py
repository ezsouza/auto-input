import unittest
import time
from unittest.mock import Mock, patch
import win32con

from core.window_manager import WindowTarget
from core.input_history import InputHistory
from desktop.api import DesktopAPI
from pynput.keyboard import Key


class RunMonitorTests(unittest.TestCase):
    def setUp(self):
        self.api = DesktopAPI()
        self.addCleanup(self.api.stop, "all")
        self.mouse = self.api._mouse
        self.mouse.mouse_controller = Mock()
        self.api._wm.input_pause = Mock(return_value=None)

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
        self.api._wm.input_pause.return_value = "waiting_focus"
        self.mouse.start(.05, "left", "single", 1, WindowTarget(123, 5, "Editor", "edit.exe"))
        self.api._captured = "f4"
        snapshot = self.api._monitor.snapshot()
        self.assertEqual(snapshot["mouse"]["state"], "waiting_focus")
        self.assertTrue(snapshot["mouse"]["armed"])
        self.assertEqual(snapshot["mouse"]["target"], "Editor")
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

    def test_pulse_shows_pauses_and_measured_spacing(self):
        history = InputHistory()
        history.reset(.1, 10)
        with patch("core.input_history.time.monotonic", side_effect=[1, 1.2, 1.3, 4.3, 9.3]):
            history.record()
            history.record()
            history.set_state("batch_wait")
            history.set_state("user_paused")
            history.set_state("batch_wait")
        timing = history.timing(10.3)
        self.assertAlmostEqual(timing["lastGap"], .2)
        self.assertAlmostEqual(timing["pausedFor"], 4)
        self.assertEqual((timing["interval"], timing["batchPause"]), (.1, 10))
        self.assertTrue(all(timing["pauses"]))
        self.assertFalse(any(history.bins(103)))

    def test_protected_pair_resumes_and_restarts_from_monitor(self):
        api = self.api
        api._wm.input_pause.return_value = "studio_protected"
        api._keyboard.keyboard_controller = Mock()
        mouse = {"mode": "total", "button": "left", "total_count": 3}
        keys = {"keys": ["a", "b"], "interval": .1, "repeat": 1,
                "use_custom_press": False, "press_duration": .1}
        api.start("both", {"mouse": mouse, "keyboard": keys}, 0)
        time.sleep(.12)
        snap = api._monitor.snapshot()
        self.assertTrue(all(snap[c]["state"] == "studio_protected" for c in ("mouse", "keyboard")))
        self.assertTrue(any(snap["pulse"]["mousePauses"]))
        self.assertFalse(snap["clicks"] or snap["sequences"])
        self.mouse.mouse_controller.click.assert_not_called()
        api._keyboard.keyboard_controller.press.assert_not_called()
        api._key(Key.f9)
        api._wm.input_pause.return_value = None
        time.sleep(.15)
        self.mouse.mouse_controller.click.assert_not_called()
        api._key(Key.f8)
        self.mouse.click_thread.join(1)
        api._keyboard.keyboard_thread.join(1)
        snap = api._monitor.snapshot()
        self.assertEqual((snap["clicks"], snap["sequences"]), (3, 1))
        self.assertTrue(snap["canRestart"])
        api._monitor.restart()
        self.mouse.click_thread.join(1)
        api._keyboard.keyboard_thread.join(1)
        self.assertEqual(self.mouse.mouse_controller.click.call_count, 6)
        self.assertEqual(api._keyboard.keyboard_controller.press.call_count, 4)

    def test_monitor_stop_then_restart_and_quick_edit_one_channel(self):
        api = self.api
        api._wm.input_pause.return_value = "studio_protected"
        api._window = Mock()
        api.start("both", {"mouse": {"mode": "continuous", "button": "left"},
                           "keyboard": {"keys": ["x"], "interval": .1, "repeat": 0,
                                        "use_custom_press": False, "press_duration": .1}}, 0)
        snap = api._monitor.stop_all()
        self.assertTrue(snap["canRestart"])
        self.assertFalse(snap["mouse"]["armed"] or snap["keyboard"]["armed"])
        snap = api._monitor.restart()
        self.assertTrue(snap["mouse"]["armed"] and snap["keyboard"]["armed"])
        api._monitor.edit("mouse")
        self.assertFalse(self.mouse.is_clicking)
        self.assertTrue(api._keyboard.is_running)
        api._window.restore.assert_called_once()
        api._window.evaluate_js.assert_called_once()

    def test_pausing_mid_sequence_and_mid_batch_preserves_position(self):
        kb = self.api._keyboard
        pressed = []
        def press(key, duration):
            pressed.append(key)
            if len(pressed) == 1:
                kb.control.paused.set()
            return True
        kb._press_key_default = press
        kb.set_keys_sequence(["a", "b", "c"])
        kb.start(.02, 1)
        kb.keyboard_thread.join(.1)
        self.assertEqual(pressed, ["a"])
        self.api._monitor.resume_all()
        kb.keyboard_thread.join(1)
        self.assertEqual(pressed, ["a", "b", "c"])

        self.mouse.start(.01, "left", "single", 1, batch_pause=.4)
        end = time.monotonic() + 1
        while self.mouse.status != "batch_wait" and time.monotonic() < end:
            time.sleep(.005)
        self.api._monitor.pause_all()
        time.sleep(.45)
        self.assertEqual(self.mouse.metrics()["clicks"], 1)
        self.api._monitor.resume_all()
        time.sleep(.08)
        self.assertEqual(self.mouse.metrics()["clicks"], 1)
        end = time.monotonic() + 1
        while self.mouse.metrics()["clicks"] == 1 and time.monotonic() < end:
            time.sleep(.01)
        self.assertEqual(self.mouse.metrics()["clicks"], 2)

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

    def test_start_opens_compact_only_after_target_receives_focus(self):
        api = self.api
        target = WindowTarget(321, 42, "Roblox", "RobloxPlayerBeta.exe")
        api._wm.get_window_hwnd = Mock(return_value=target.hwnd)
        api._wm.focus_window = Mock()
        api._wm.is_window_active = Mock()
        api._mouse.start = Mock(return_value=True)
        api._keyboard.start = Mock(return_value=True)
        mouse = {"mode": "continuous", "button": "left", "target": vars(target)}
        keyboard = {"keys": ["a"], "interval": .1, "repeat": 0,
                    "use_custom_press": False, "press_duration": .1}
        with patch.object(api._monitor, "_enter_compact") as compact:
            for channel, settings in (("mouse", mouse), ("both", {"mouse": mouse, "keyboard": keyboard})):
                for focused in (True, False):
                    with self.subTest(channel=channel, focused=focused):
                        compact.reset_mock()
                        api._wm.focus_window.reset_mock()
                        api._wm.is_window_active.return_value = focused
                        api.start(channel, settings, 0)
                        api._wm.focus_window.assert_called_once_with(target.hwnd)
                        self.assertEqual(compact.call_count, int(focused))
            compact.reset_mock()
            api.start("mouse", {**mouse, "target": None}, 0)
            compact.assert_not_called()

    def test_compact_preserves_foreground_and_shows_monitor_even_after_a_short_run(self):
        monitor = self.api._monitor
        monitor._main_hwnd, monitor._hwnd = 12, 11
        with patch("desktop.monitor.win32gui") as gui:
            gui.IsIconic.side_effect = [False, True]
            gui.IsWindowVisible.return_value = False
            monitor._enter_compact()
            self.assertEqual([c.args for c in gui.ShowWindow.call_args_list], [
                (12, win32con.SW_SHOWMINNOACTIVE), (11, win32con.SW_SHOWNOACTIVATE)])
            gui.SetForegroundWindow.assert_not_called()
