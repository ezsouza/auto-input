"""
Auto Clicker - Funcionalidade de clique automático do mouse
Gerencia a lógica de cliques automáticos
"""
from ctypes import POINTER, Structure, WinDLL, byref, c_size_t, sizeof
from ctypes.wintypes import DWORD, LONG, UINT
import threading
import time
from core.input_history import InputHistory
from core.run_control import RunControl
from pynput.mouse import Button, Controller as MouseController
import win32api
import win32con
import pywintypes
import win32gui
from core.cursor_lock import CursorAreaLock


class _MouseInput(Structure):
    _fields_ = [("dx", LONG), ("dy", LONG), ("mouseData", DWORD), ("dwFlags", DWORD),
                ("time", DWORD), ("dwExtraInfo", c_size_t)]


class _MouseEvent(Structure):
    # MOUSEINPUT is the largest member of the Windows INPUT union.
    _fields_ = [("type", DWORD), ("mouse", _MouseInput)]


_send_input = WinDLL("user32", use_last_error=True).SendInput
_send_input.argtypes = (UINT, POINTER(_MouseEvent), LONG)
_send_input.restype = UINT


def _send_mouse_event(flag):
    event = _MouseEvent(type=0, mouse=_MouseInput(dwFlags=flag))
    return _send_input(1, byref(event), sizeof(event)) == 1


class AutoClicker:
    """Gerencia funcionalidade de auto clicker"""
    
    def __init__(self, window_manager):
        self.window_manager = window_manager
        self.mouse_controller = MouseController()
        self.click_thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self.target = None
        self.batches = 0
        self._clicks = 0
        self.history = InputHistory()
        self.control = RunControl(self.history, self._stop_event)

    @property
    def status(self):
        return self.history.state

    def _sent(self, amount=1):
        with self._lock:
            self._clicks += amount
            self.history.record(amount)

    def metrics(self):
        with self._lock:
            return {"clicks": self._clicks, "batches": self.batches,
                    "rate": self.history.last_second()}

    @property
    def is_clicking(self):
        return self.click_thread is not None and self.click_thread.is_alive()
        
    def start(self, interval, button, click_type, count, target_window=None, *, batch_pause=None, areas=(), lock_cursor=False):
        """Inicia o auto clicker"""
        if count < 0 or (batch_pause is not None and
                         (count == 0 or not 0 < batch_pause <= threading.TIMEOUT_MAX)):
            raise ValueError("Invalid click batch")
        if areas and target_window is None:
            raise ValueError("Click areas require a target window")
        areas = tuple(tuple(area) for area in areas)
        if lock_cursor and not areas:
            raise ValueError("Marque uma área / Mark a click area")
        with self._lock:
            if self.is_clicking:
                return False
            self._stop_event.clear()
            self.control.paused.clear()
            self.target = target_window
            self._clicks = self.batches = 0
            self.history.reset(interval, batch_pause)
            self.history.set_state(self.window_manager.input_pause(target_window, mouse=True,
                                                                   follow_pointer=not areas) or "running")
            self.click_thread = threading.Thread(
                target=self._auto_click_loop,
                args=(interval, button, click_type, count, target_window, batch_pause, areas, lock_cursor),
                daemon=True
            )
            self.click_thread.start()
            return True
    
    def stop(self):
        """Para o auto clicker"""
        with self._lock:
            self._stop_event.set()
            thread = self.click_thread
        if thread:
            thread.join(timeout=1.0)
    
    def _auto_click_loop(self, interval, button, click_type, count, target_window, batch_pause, areas, lock_cursor):
        guard = CursorAreaLock(self.window_manager, target_window) if lock_cursor else None
        try:
            self._run(interval, button, click_type, count, target_window, batch_pause, areas, guard)
        except (OSError, pywintypes.error):
            self.history.set_state("lock_interrupted" if guard else "input_blocked")
        finally:
            if guard:
                guard.release()
            if self.status not in ("target_missing", "lock_interrupted", "input_blocked", "send_failed"):
                self.history.set_state("stopped")

    def _run(self, interval, button, click_type, count, target_window, batch_pause, areas, guard):
        """Loop principal do auto clicker"""
        clicks = 2 if click_type == "double" else 1
        
        button_map = {
            "left": Button.left,
            "right": Button.right,
            "middle": Button.middle
        }
        mouse_button = button_map.get(button, Button.left)
        
        executed = 0
        area_index = 0
        unclip = guard.unclip if guard else None
        def destination():
            return self.window_manager.input_pause(target_window, mouse=True, follow_pointer=not areas)

        while self.control.checkpoint(unclip):
            delay = interval
            if target_window is not None and not self.window_manager.get_window_hwnd(target_window):
                self.history.set_state("target_missing")
                return
            area = areas[area_index] if areas else None
            if guard and guard.bounds is not None:
                guard.update(area)
            pause = destination()
            if pause:
                self.history.set_state(pause)
                self.control.delay(min(interval, 0.1), release=unclip)
                continue
            if guard:
                guard.update(area)
            if self._send_click(target_window, area, mouse_button, clicks):
                self.history.set_state("running")
                if areas:
                    area_index = (area_index + 1) % len(areas)
                executed += 1
                if executed == count:
                    self.batches += 1
                    if batch_pause is None:
                        return
                    executed = 0
                    self.history.set_state("batch_wait")
                    delay = batch_pause
            else:
                delay = min(interval, 0.1)
            between_inputs = self.status == "running"
            def observe():
                if target_window and not self.window_manager.get_window_hwnd(target_window):
                    self.history.set_state("target_missing")
                    self._stop_event.set()
                    return
                if guard and guard.bounds is not None:
                    guard.update(area)
                if between_inputs and interval > .1:
                    self.history.set_state(destination() or "running")
            self.control.delay(delay, observe, unclip)
    
    def _send_click(self, target, area, button, clicks):
        if target is None:
            for _ in range(clicks):
                pause = self.window_manager.input_pause(None, mouse=True)
                if self._stop_event.is_set() or pause:
                    if pause:
                        self.history.set_state(pause)
                    return False
                self.mouse_controller.click(button)
                self._sent()
            return True

        hwnd = self.window_manager.get_window_hwnd(target)
        if not hwnd:
            return False
        messages = {
            Button.left: (win32con.WM_LBUTTONDOWN, win32con.WM_LBUTTONUP, win32con.MK_LBUTTON),
            Button.right: (win32con.WM_RBUTTONDOWN, win32con.WM_RBUTTONUP, win32con.MK_RBUTTON),
            Button.middle: (win32con.WM_MBUTTONDOWN, win32con.WM_MBUTTONUP, win32con.MK_MBUTTON),
        }
        down, up, mask = messages[button]
        try:
            _, _, width, height = win32gui.GetClientRect(hwnd)
            if not width or not height:
                self.history.set_state("waiting_point")
                return False
            if area is None:
                x, y = win32gui.ScreenToClient(hwnd, self.mouse_controller.position)
            else:
                left, top, right, bottom = area
                x = round((left + right) / 2 * (width - 1))
                y = round((top + bottom) / 2 * (height - 1))
            if not (0 <= x < width and 0 <= y < height):
                self.history.set_state("waiting_point")
                return False
            if target.is_roblox:
                return self._click_foreground(target, (x, y), area is not None, button, clicks)
            point = win32api.MAKELONG(x, y)
            for _ in range(clicks):
                if self._stop_event.is_set() or not self.window_manager.is_window_active(target):
                    self.history.set_state("waiting_focus")
                    return False
                win32gui.SendMessageTimeout(hwnd, down, mask, point, win32con.SMTO_ABORTIFHUNG, 150)
                time.sleep(0.01)
                if not self.window_manager.get_window_hwnd(target):
                    return False
                win32gui.SendMessageTimeout(hwnd, up, 0, point, win32con.SMTO_ABORTIFHUNG, 150)
                self._sent()
            return True
        except (OSError, pywintypes.error):
            self.history.set_state("send_failed")
            return False

    def _click_foreground(self, target, client_point, move_cursor, button, clicks):
        flags = {
            Button.left: (win32con.MOUSEEVENTF_LEFTDOWN, win32con.MOUSEEVENTF_LEFTUP, win32con.VK_LBUTTON),
            Button.right: (win32con.MOUSEEVENTF_RIGHTDOWN, win32con.MOUSEEVENTF_RIGHTUP, win32con.VK_RBUTTON),
            Button.middle: (win32con.MOUSEEVENTF_MIDDLEDOWN, win32con.MOUSEEVENTF_MIDDLEUP, win32con.VK_MBUTTON),
        }
        down, up, vk = flags[button]
        for i in range(clicks):
            if i and self._stop_event.wait(0.05):
                return False
            if self._stop_event.is_set() or not self.window_manager.is_window_active(target):
                self.history.set_state("waiting_focus")
                return False
            point = win32gui.ClientToScreen(target.hwnd, client_point)
            if win32api.GetAsyncKeyState(vk) & 0x8000:
                self.history.set_state("waiting_release")
                return False
            if not self._point_on_target(target, point):
                self.history.set_state("waiting_point")
                return False
            if move_cursor and win32api.GetCursorPos() != point:
                win32api.SetCursorPos(point)
                if self._stop_event.wait(0.03):
                    return False
            if not self.window_manager.is_window_active(target) or self._stop_event.is_set():
                self.history.set_state("waiting_focus")
                return False
            if win32api.GetCursorPos() != point:
                self.history.set_state("cursor_moved")
                return False
            if not self._point_on_target(target, point):
                self.history.set_state("waiting_point")
                return False
            if not _send_mouse_event(down):
                self._stop_event.set()
                self.history.set_state("input_blocked")
                return False
            try:
                self._stop_event.wait(0.05)
            finally:
                released = _send_mouse_event(up)
            if not released:
                self.history.set_state("input_blocked")
                self._stop_event.set()
                return False
            self._sent()
        return True

    @staticmethod
    def _point_on_target(target, point):
        hit = win32gui.WindowFromPoint(point)
        return bool(hit and win32gui.GetAncestor(hit, win32con.GA_ROOT) == target.hwnd)
