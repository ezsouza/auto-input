import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from pynput.keyboard import Key

from desktop.api import DesktopAPI
from desktop.picker import run_picker


class AreaPickerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "area.json"
        self.target = {"hwnd": 123, "pid": 42, "title": "Target", "executable": "target.exe"}
        self.path.write_text(json.dumps([self.target, [], "Drag", "Cancel (Esc)"]), "utf-8")

    def test_escape_while_waiting_returns_no_area(self):
        api = DesktopAPI()
        api._picker_cancel = self.path.with_suffix(".cancel")
        with patch("desktop.picker.WindowManager") as wm, patch("desktop.picker.select_rectangle") as root:
            wm.return_value.is_window_active.return_value = False
            with patch("desktop.picker.time.sleep", side_effect=lambda _: api._key(Key.esc)):
                run_picker(self.path)
            root.assert_not_called()
        self.assertEqual(json.loads(self.path.read_text("utf-8")), {"area": None})

    def test_closed_target_returns_localizable_code(self):
        with patch("desktop.picker.WindowManager") as wm:
            wm.return_value.get_window_hwnd.return_value = None
            run_picker(self.path)
        self.assertEqual(json.loads(self.path.read_text("utf-8")), {"error": "PICK_CLOSED"})

    def test_failed_helper_does_not_expose_command(self):
        from core.window_manager import WindowTarget
        api = DesktopAPI()
        with patch.object(api, "_target", return_value=WindowTarget(**self.target)), \
             patch.object(api._wm, "focus_window"), \
             patch("desktop.api.subprocess.run", return_value=Mock(returncode=1)), \
             self.assertRaisesRegex(ValueError, "^PICK_FAILED$"):
            api.pick_area(self.target, [], "Drag", "Cancel (Esc)")
        self.assertIsNone(api._picker_cancel)
