import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from core.updater import check_for_updates, validate_release
from desktop.api import DesktopAPI


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.tag = "v1.10.0"
        self.url = "https://github.com/example/studio/releases/download/v1.10.0/AutoClicker-Setup-1.10.0.exe"
        self.release = {"draft": False, "prerelease": False, "tag_name": self.tag,
                        "html_url": "https://github.com/example/studio/releases/tag/" + self.tag,
                        "assets": [{"state": "uploaded", "browser_download_url": self.url}]}

    def check(self, minimum, current="1.1.0"):
        with patch("core.updater._read", side_effect=[
            self.release, {"minimum_version": minimum, "reason": "security"}
        ]):
            return check_for_updates(current)

    def test_minimum_survives_a_later_optional_release(self):
        self.assertTrue(self.check("1.2.0")["required"])
        self.assertFalse(self.check("1.2.0", "1.2.0")["required"])
        self.assertEqual(self.check("1.0.0")["download_url"], self.url)
        self.assertIsNone(self.check("1.0.0", "1.10.0"))

    def test_only_a_downloadable_stable_installer_can_force_an_update(self):
        with self.assertRaises(ValueError):
            self.check("2.0.0")
        self.release["assets"][0]["browser_download_url"] = "https://example.org/setup.exe"
        with self.assertRaises(ValueError):
            self.check("1.2.0")
        for flag in ("draft", "prerelease"):
            self.release[flag] = True
            with self.assertRaises(ValueError):
                self.check("1.2.0")
            self.release[flag] = False

    def test_required_update_stops_both_and_remains_enforced_offline_after_restart(self):
        release = self.check("1.2.0")
        with tempfile.TemporaryDirectory() as tmp:
            api = DesktopAPI()
            api._update_cache = Path(tmp) / "update.json"
            api._wm.input_pause = Mock(return_value="studio_protected")
            self.addCleanup(api.stop, "all")
            api.start("both", {"mouse": {"mode": "continuous", "button": "left"},
                               "keyboard": {"keys": ["x"], "interval": .1, "repeat": 0,
                                            "use_custom_press": False, "press_duration": .1}}, 0)
            with patch("desktop.api.check_for_updates", return_value=release):
                self.assertTrue(api.update_info()["release"]["required"])
            self.assertFalse(api._mouse.is_clicking or api._keyboard.is_running)
            self.assertIsNone(validate_release(json.loads(api._update_cache.read_text()), "1.10.0"))
            fresh = DesktopAPI()
            fresh._update_cache = api._update_cache
            with patch("desktop.api.UPDATE_CHECK_ENABLED", False), patch.object(fresh._listener, "start"):
                fresh._bind(Mock())
            with patch("desktop.api.check_for_updates", side_effect=OSError):
                self.assertEqual(fresh.update_info(), {"state": "unavailable", "release": release})
            for channel in ("mouse", "keyboard", "both"):
                with self.assertRaisesRegex(ValueError, "UPDATE_REQUIRED"):
                    fresh.start(channel, {}, 0)
