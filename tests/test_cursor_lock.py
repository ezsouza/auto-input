import threading
import unittest
from unittest.mock import Mock, call, patch

from pynput.keyboard import Key

from core.auto_clicker import AutoClicker
from core.window_manager import WindowTarget
from desktop.api import DesktopAPI


class CursorLockTests(unittest.TestCase):
    def setUp(self):
        self.target = WindowTarget(123, 42, "Target", "target.exe")
        self.manager = Mock()
        self.manager.input_pause.return_value = None
        self.manager.is_window_active.return_value = True
        self.engine = AutoClicker(self.manager)
        self.engine._send_click = Mock(return_value=True)
        self.clip = self.enter_patch("core.cursor_lock._set_clip")
        self.enter_patch("win32gui.GetClientRect", return_value=(0, 0, 101, 101))
        self.enter_patch("win32gui.ClientToScreen", return_value=(-100, 10))
        self.enter_patch("win32api.MonitorFromRect", return_value=1)
        self.addCleanup(self.engine.stop)
        self.areas = [(0, 0, .5, .5), (.5, .5, 1, 1)]

    def enter_patch(self, name, **kwargs):
        context = patch(name, **kwargs)
        self.addCleanup(context.stop)
        return context.start()

    def start(self, total, **kwargs):
        self.engine.start(.01, "left", "single", total, self.target, areas=self.areas, **kwargs)

    def test_clips_each_area_and_releases_at_end(self):
        self.start(2, lock_cursor=True)
        self.engine.click_thread.join(1)
        self.assertEqual(self.clip.call_args_list, [
            call((-100, 10, -49, 61)), call((-50, 60, 1, 111)), call(None)])

    def test_default_run_leaves_cursor_free(self):
        self.start(1)
        self.engine.click_thread.join(1)
        self.clip.assert_not_called()

    def test_focus_loss_during_long_pause_releases_cursor(self):
        self.engine._send_click.side_effect = lambda *args: setattr(self.manager.is_window_active, "return_value", False) or True
        self.start(1, lock_cursor=True, batch_pause=120)
        self.engine.click_thread.join(1)
        self.assertFalse(self.engine.is_clicking)
        self.assertEqual(self.engine.status, "lock_interrupted")
        self.clip.assert_called_with(None)

    def test_global_f9_releases_cursor_during_batch_pause(self):
        clipped = threading.Event()
        released = threading.Event()
        self.clip.side_effect = lambda rect: clipped.set() if rect else released.set()
        self.start(1, lock_cursor=True, batch_pause=120)
        self.assertTrue(clipped.wait(1))
        api = DesktopAPI()
        api._mouse = self.engine
        api._key(Key.f9)
        self.assertTrue(released.wait(1))
        self.assertEqual(api._monitor.snapshot()["mouse"]["state"], "user_paused")
        self.clip.assert_called_with(None)

    def test_unconfirmed_lock_from_profile_cannot_start(self):
        api = DesktopAPI()
        row = {"mode": "continuous", "target": None, "areas": self.areas, "lock_cursor": True}
        with patch.object(api, "_target", return_value=self.target), self.assertRaises(ValueError):
            api.start("mouse", row, 0)
        self.clip.assert_not_called()
