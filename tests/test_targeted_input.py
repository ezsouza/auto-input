import os
import unittest
from contextlib import ExitStack
from unittest.mock import Mock, patch

from pynput.keyboard import Key
from pynput.mouse import Button
import win32api
import win32con
import win32gui

from core.auto_clicker import AutoClicker
from core.auto_keyboard import AutoKeyboard
from core.window_manager import WindowManager, WindowTarget


class TargetedInputTests(unittest.TestCase):
    def setUp(self):
        self.messages = []
        cls = win32gui.WNDCLASS()
        cls.lpszClassName = "AutoInputTestTarget"
        cls.hInstance = win32api.GetModuleHandle(None)
        cls.lpfnWndProc = self.handle_message
        atom = win32gui.RegisterClass(cls)
        self.addCleanup(win32gui.UnregisterClass, atom, cls.hInstance)
        hwnd = win32gui.CreateWindow(atom, "Test", win32con.WS_POPUP, 0, 0, 201, 101,
                                     0, 0, cls.hInstance, None)
        self.addCleanup(win32gui.DestroyWindow, hwnd)
        self.target = WindowTarget(hwnd, os.getpid(), "Test", "python.exe")
        self.manager = WindowManager()
        self.clicker = AutoClicker(self.manager)
        self.clicker.mouse_controller = Mock()

    def handle_message(self, hwnd, msg, wparam, lparam):
        if msg in (win32con.WM_LBUTTONDOWN, win32con.WM_LBUTTONUP,
                   win32con.WM_KEYDOWN, win32con.WM_KEYUP):
            self.messages.append((msg, wparam, lparam))
            return 0
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def test_studio_host_children_owned_dialogs_and_pointer_over_monitor(self):
        manager = WindowManager(studio_pid=10)
        with patch("win32gui.GetForegroundWindow", return_value=1) as foreground, \
             patch("win32api.GetCursorPos", return_value=(30, 40)), \
             patch("win32gui.WindowFromPoint", return_value=2) as under_pointer, \
             patch("win32gui.GetAncestor", side_effect=lambda h, flag: 3 if h == 2 else h), \
             patch("win32process.GetWindowThreadProcessId", side_effect=lambda h: (1, 10 if h == 3 else 50)):
            self.assertEqual(manager.input_pause(None, mouse=True), "studio_protected")
            self.assertIsNone(manager.input_pause(None))
            foreground.return_value = 2
            under_pointer.return_value = 1
            self.assertEqual(manager.input_pause(None), "studio_protected")
            foreground.return_value = 1
            self.assertIsNone(manager.input_pause(None, mouse=True))
            manager.picking_area = True
            self.assertEqual(manager.input_pause(None), "studio_protected")

    def test_client_center_and_keys_only_reach_the_chosen_window(self):
        with patch("win32gui.GetForegroundWindow", return_value=self.target.hwnd):
            self.assertTrue(self.clicker._send_click(self.target, (0, 0, 0.5, 1), Button.left, 1))
            kb = AutoKeyboard(self.manager)
            self.assertTrue(kb._send_target_key(self.target, Key.f5, 0))
        self.assertEqual([m[0] for m in self.messages], [
            win32con.WM_LBUTTONDOWN, win32con.WM_LBUTTONUP, win32con.WM_KEYDOWN, win32con.WM_KEYUP])
        self.assertEqual(self.messages[0][2], win32api.MAKELONG(50, 50))
        self.assertEqual(self.messages[2][1], win32con.VK_F5)
        self.clicker.mouse_controller.click.assert_not_called()

    def test_no_global_fallback_on_focus_loss_missing_hwnd_or_delivery_failure(self):
        area = (0, 0, 1, 1)
        with patch("win32gui.GetForegroundWindow", return_value=0):
            self.assertFalse(self.clicker._send_click(self.target, area, Button.left, 1))
        stale = WindowTarget(self.target.hwnd, self.target.pid + 1, "Test", "python.exe")
        self.assertFalse(self.clicker._send_click(stale, area, Button.left, 1))
        with patch("win32gui.GetForegroundWindow", return_value=self.target.hwnd), \
             patch("win32gui.SendMessageTimeout", side_effect=OSError):
            self.assertFalse(self.clicker._send_click(self.target, area, Button.left, 1))
        self.assertFalse(self.messages)
        self.clicker.mouse_controller.click.assert_not_called()

    def test_game_uses_mouse_input_only_at_the_verified_foreground_point(self):
        game = WindowTarget(self.target.hwnd, self.target.pid, "Roblox", "RobloxPlayerBeta.exe")
        point = win32gui.ClientToScreen(game.hwnd, (50, 50))
        with ExitStack() as stack:
            def mock(name, **args):
                return stack.enter_context(patch(name, **args))

            mock("win32gui.GetForegroundWindow", return_value=game.hwnd)
            hit = mock("win32gui.WindowFromPoint", return_value=game.hwnd)
            mock("win32api.GetAsyncKeyState", return_value=0)
            cursor = mock("win32api.GetCursorPos", side_effect=[(0, 0), point])
            move = mock("win32api.SetCursorPos")
            send = mock("core.auto_clicker._send_mouse_event", return_value=True)
            area = (0, 0, 0.5, 1)
            self.assertTrue(self.clicker._send_click(game, area, Button.left, 1))
            move.assert_called_once_with(point)
            self.assertEqual([call.args[0] for call in send.call_args_list],
                             [win32con.MOUSEEVENTF_LEFTDOWN, win32con.MOUSEEVENTF_LEFTUP])
            send.reset_mock()
            # Another window covers the point, or the game locks the cursor elsewhere.
            hit.return_value = 0
            self.assertFalse(self.clicker._send_click(game, area, Button.left, 1))
            hit.return_value = game.hwnd
            cursor.side_effect = [(0, 0), (0, 0)]
            self.assertFalse(self.clicker._send_click(game, area, Button.left, 1))
            send.assert_not_called()

    def test_stop_after_game_press_still_releases_button(self):
        game = WindowTarget(self.target.hwnd, self.target.pid, "Roblox", "RobloxPlayerBeta.exe")
        point = win32gui.ClientToScreen(game.hwnd, (10, 10))
        flags = []

        def send(flag):
            flags.append(flag)
            self.clicker._stop_event.set()
            return True

        with patch("win32gui.GetForegroundWindow", return_value=game.hwnd), \
             patch("win32gui.WindowFromPoint", return_value=game.hwnd), \
             patch("win32api.GetCursorPos", return_value=point), \
             patch("win32api.GetAsyncKeyState", return_value=0), \
             patch("core.auto_clicker._send_mouse_event", side_effect=send):
            self.clicker._click_foreground(game, (10, 10), False, Button.left, 2)
        self.assertEqual(flags, [win32con.MOUSEEVENTF_LEFTDOWN, win32con.MOUSEEVENTF_LEFTUP])

    def test_areas_cycle_across_batches(self):
        areas = [(0, 0, 0, 0), (0.5, 0.5, 1, 1)]
        sent = []
        def record(target, area, button, clicks):
            sent.append(area)
            if len(sent) == 4:
                self.clicker._stop_event.set()
            return True
        with patch.object(self.manager, "input_pause", return_value=None), \
             patch.object(self.clicker, "_send_click", side_effect=record):
            self.clicker.start(0.01, "left", "single", 3, self.target, batch_pause=0.01, areas=areas)
            self.clicker.click_thread.join(1)
            self.clicker.stop()
        self.assertEqual(sent, areas * 2)
