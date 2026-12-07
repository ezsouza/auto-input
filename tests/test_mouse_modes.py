import unittest
from unittest.mock import Mock
from threading import Event

from pynput.keyboard import Key

from desktop.api import DesktopAPI


class MouseModeTests(unittest.TestCase):
    def setUp(self):
        self.api = DesktopAPI()
        self.api._wm.input_pause = Mock(return_value=None)
        self.addCleanup(self.api.stop, "all")
        self.clicked = Event()
        self.api._mouse._send_click = Mock(side_effect=lambda *args: self.clicked.set() or True)

    def test_continuous_until_f9(self):
        self.api.start("mouse", {"mode": "continuous", "button": "left"}, 0)
        self.assertTrue(self.clicked.wait(1))
        self.assertTrue(self.api._mouse.is_clicking)
        self.api._key(Key.f9)
        self.assertEqual(self.api.status()["status"], "user_paused")
        self.api._key(Key.f8)
        self.assertFalse(self.api._mouse.control.paused.is_set())

    def test_total_and_legacy_profiles(self):
        self.api.start("mouse", {"mode": "total", "button": "left", "total_count": "3"}, 0)
        self.api._mouse.click_thread.join(1)
        self.assertEqual(self.api._mouse._send_click.call_count, 3)
        legacy = {"button": "left", "click_type": "double", "repeat": "5",
                  "interval": 0.1, "repeat_batches": True, "batch_pause": "2"}
        settings = self.api._prepare_mouse(legacy, False)
        self.assertEqual((settings["count"], settings["click_type"], settings["batch_pause"]), (5, "double", 2))
        with self.assertRaises(ValueError):
            self.api.start("mouse", {"mode": "total", "total_count": "0"}, 0)
