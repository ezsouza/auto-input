import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from pynput.keyboard import Key

from core.profiles import ProfileStore
from desktop.api import DesktopAPI


class ProfileScopeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.api = DesktopAPI()
        self.api._profiles = ProfileStore(Path(folder.name) / "profiles.db")
        self.api._mouse._send_click = Mock(return_value=True)
        self.api._keyboard._press_key_default = Mock()
        self.addCleanup(self.api.stop, "all")
        self.mouse = {"button": "left", "mode": "continuous", "target": None}
        self.keyboard = {"keys": ["f5"], "interval": .1, "repeat": 0, "use_custom_press": False,
                         "press_duration": 1, "target": None}

    def test_catalog_and_loading_one_while_other_is_running(self):
        self.api._profiles.save("Antigo", {"mouse": self.mouse, "keyboard": self.keyboard})
        for channel in ("mouse", "keyboard"):
            self.api.save_profile(channel, {channel: getattr(self, channel)}, False)
        catalog = {item["name"]: item["scope"] for item in self.api._profiles.catalog()}
        self.assertEqual(catalog, {"Antigo": "both", "mouse": "mouse", "keyboard": "keyboard"})
        self.api.start("both", {"mouse": self.mouse, "keyboard": self.keyboard}, 0)
        self.assertTrue(self.api._mouse.is_clicking and self.api._keyboard.is_running)
        self.assertEqual(self.api.load_profile("mouse"), {"mouse": self.mouse})
        self.assertFalse(self.api._mouse.is_clicking)
        self.assertTrue(self.api._keyboard.is_running)
        self.api._key(Key.f9)
        self.assertFalse(self.api._keyboard.is_running)

    def test_invalid_keyboard_does_not_start_mouse(self):
        with self.assertRaisesRegex(ValueError, "EMPTY_KEYS"):
            self.api.start("both", {"mouse": self.mouse, "keyboard": {**self.keyboard, "keys": []}}, 0)
        self.api._mouse._send_click.assert_not_called()

    def test_join_an_active_mouse_run_without_restarting_it(self):
        self.api.start("mouse", self.mouse, 0)
        thread = self.api._mouse.click_thread
        state = self.api.start("both", {"mouse": self.mouse, "keyboard": self.keyboard}, 0)
        self.assertTrue(state["mouse"] and state["keyboard"])
        self.assertIs(thread, self.api._mouse.click_thread)
