"""
Auto Keyboard - Funcionalidade de pressionamento automático de teclas
Gerencia a lógica de automação de teclado
"""
import threading
from core.input_history import InputHistory
from core.run_control import RunControl
import time
import pywintypes
import win32gui
from pynput.keyboard import Controller as KeyboardController, Key, KeyCode
import win32api
import win32con


class AutoKeyboard:
    """Gerencia funcionalidade de auto keyboard"""
    
    def __init__(self, window_manager):
        self.window_manager = window_manager
        self.keyboard_controller = KeyboardController()
        self.is_running = False
        self.keyboard_thread = None
        self._stop_event = threading.Event()
        self.keys_sequence = []
        self.history = InputHistory()
        self.control = RunControl(self.history, self._stop_event)
        self.target = None
        self.sequences = 0
        
    @property
    def status(self):
        return self.history.state

    def set_keys_sequence(self, keys_list):
        """Define a sequência de teclas a serem pressionadas"""
        self.keys_sequence = keys_list
    
    def start(self, interval, count, use_custom_press=False, press_duration=0, target_window=None):
        """Inicia o auto keyboard"""
        if self.is_running or (self.keyboard_thread and self.keyboard_thread.is_alive()) or not self.keys_sequence:
            return False
        
        self._stop_event.clear()
        self.control.paused.clear()
        self.history.reset(interval)
        self.target = target_window
        self.history.set_state(self.window_manager.input_pause(target_window) or "running")
        self.sequences = 0
        self.is_running = True
        self.keyboard_thread = threading.Thread(
            target=self._auto_keyboard_loop,
            args=(interval, count, use_custom_press, press_duration, target_window),
            daemon=True
        )
        self.keyboard_thread.start()
        return True
    
    def stop(self):
        """Para o auto keyboard"""
        self._stop_event.set()
        self.is_running = False
        if self.keyboard_thread and self.keyboard_thread.ident is not None:
            self.keyboard_thread.join(timeout=1.0)
    
    def _auto_keyboard_loop(self, interval, count, use_custom_press, press_duration, target):
        keys = tuple(self.keys_sequence)
        duration = press_duration if use_custom_press else 0
        completed = index = 0
        try:
            while (count == 0 or completed < count) and self.control.checkpoint():
                if target is not None and not self.window_manager.get_window_hwnd(target):
                    self.history.set_state("target_missing")
                    break
                pause = self.window_manager.input_pause(target)
                if pause:
                    self.history.set_state(pause)
                    self._stop_event.wait(0.1)
                    continue
                if target is None:
                    sent = self._press_key_default(keys[index], duration)
                else:
                    sent = self._send_target_key(target, keys[index], duration)
                if not sent:
                    self.history.set_state(self.window_manager.input_pause(target) or "send_failed")
                    self.control.delay(min(interval, .1))
                    continue
                self.history.set_state("running")
                self.history.record()
                index += 1
                if index == len(keys):
                    index = 0
                    completed += 1
                    self.sequences = completed
                if not count or completed < count:
                    self.control.delay(interval, self._observe_destination if interval > .1 else None)
        finally:
            if self.status not in ("target_missing", "send_failed"):
                self.history.set_state("stopped")
            self.is_running = False

    def _observe_destination(self):
        if self.target and not self.window_manager.get_window_hwnd(self.target):
            self.history.set_state("target_missing")
            self._stop_event.set()
        else:
            self.history.set_state(self.window_manager.input_pause(self.target) or "running")

    def _send_target_key(self, target, key, duration):
        hwnd = self.window_manager.get_window_hwnd(target)
        vk = self._get_virtual_key_code(key)
        if not hwnd or vk is None or not self.window_manager.is_window_active(target):
            return False
        scan = win32api.MapVirtualKey(vk, 0)
        flags = 1 | (scan << 16)
        try:
            win32gui.SendMessageTimeout(hwnd, win32con.WM_KEYDOWN, vk, flags, win32con.SMTO_ABORTIFHUNG, 150)
            self._hold(duration or 0.01)
            if not self.window_manager.get_window_hwnd(target):
                return False
            win32gui.SendMessageTimeout(hwnd, win32con.WM_KEYUP, vk, flags | (3 << 30), win32con.SMTO_ABORTIFHUNG, 150)
            return True
        except (OSError, pywintypes.error):
            return False

    def _press_key_default(self, key, press_duration):
        """Método padrão para pressionar tecla usando pynput"""
        try:
            if self.control.paused.is_set() or self.window_manager.input_pause(None):
                return False
            value = getattr(key, "char", None) or key
            self.keyboard_controller.press(value)
            try:
                self._hold(press_duration or .01)
            finally:
                self.keyboard_controller.release(value)
            return True
        except (OSError, ValueError, pywintypes.error):
            return False

    def _hold(self, seconds):
        deadline = time.monotonic() + seconds
        while (remaining := deadline - time.monotonic()) > 0:
            if self._stop_event.wait(min(remaining, .025)) or self.control.paused.is_set():
                break
            if self.window_manager.input_pause(self.target):
                break
    
    def _get_virtual_key_code(self, key):
        """Obtém o código virtual da tecla"""
        code = getattr(key, "value", key)
        if code.vk is not None:
            return code.vk
        if code.char:
            vk = win32api.VkKeyScan(code.char)
            if vk != -1:
                return vk & 0xff
        return None

    @staticmethod
    def encode_key(key):
        if isinstance(key, Key):
            return key.name
        return {"char": key.char, "vk": key.vk, "is_dead": key.is_dead,
                "_scan": key._scan, "_flags": key._flags}

    @staticmethod
    def decode_key(value):
        # Older JSON configurations stored the display name of each key.
        if isinstance(value, str):
            if len(value) == 1:
                return KeyCode.from_char(value)
            name = value.removeprefix("Key.")
            if name in Key.__members__:
                return Key[name]
            if name.startswith("<") and name.endswith(">") and name[1:-1].isdigit():
                return KeyCode.from_vk(int(name[1:-1]))
        if isinstance(value, dict):
            char, vk = value.get("char"), value.get("vk")
            if (char is None or isinstance(char, str) and len(char) == 1) and (
                vk is None or type(vk) is int and 0 <= vk <= 255
            ) and (vk is not None or char is not None):
                return KeyCode(**value)
        raise ValueError(f"Invalid saved key: {value!r}")

    @staticmethod
    def get_key_name(key):
        if isinstance(key, Key):
            return key.name
        return key.char if key.char is not None else str(key)
