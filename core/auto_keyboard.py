"""
Auto Keyboard - Funcionalidade de pressionamento automático de teclas
Gerencia a lógica de automação de teclado
"""
import threading
from core.input_history import InputHistory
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
        self.target = None
        self.status = "idle"
        self.sequences = 0
        
    def set_keys_sequence(self, keys_list):
        """Define a sequência de teclas a serem pressionadas"""
        self.keys_sequence = keys_list
    
    def start(self, interval, count, use_custom_press=False, press_duration=0, target_window=None):
        """Inicia o auto keyboard"""
        if self.is_running or (self.keyboard_thread and self.keyboard_thread.is_alive()) or not self.keys_sequence:
            return False
        
        self._stop_event.clear()
        self.history.reset()
        self.target = target_window
        self.status = "running"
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
            while not self._stop_event.is_set() and (count == 0 or completed < count):
                if target is not None and not self.window_manager.get_window_hwnd(target):
                    self.status = "target_missing"
                    break
                if not self.window_manager.is_window_active(target):
                    self.status = "waiting_focus"
                    self._stop_event.wait(0.1)
                    continue
                if target is None:
                    sent = self._press_key_default(keys[index], duration)
                else:
                    sent = self._send_target_key(target, keys[index], duration)
                if not sent:
                    self.status = "send_failed"
                    self._stop_event.wait(interval)
                    continue
                self.status = "running"
                self.history.record()
                index += 1
                if index == len(keys):
                    index = 0
                    completed += 1
                    self.sequences = completed
                self._stop_event.wait(interval)
        finally:
            self.is_running = False

    def _send_target_key(self, target, key, duration):
        hwnd = self.window_manager.get_window_hwnd(target)
        vk = self._get_virtual_key_code(key)
        if not hwnd or vk is None or not self.window_manager.is_window_active(target):
            return False
        scan = win32api.MapVirtualKey(vk, 0)
        flags = 1 | (scan << 16)
        try:
            win32gui.SendMessageTimeout(hwnd, win32con.WM_KEYDOWN, vk, flags, win32con.SMTO_ABORTIFHUNG, 150)
            self._stop_event.wait(duration or 0.01)
            if not self.window_manager.get_window_hwnd(target):
                return False
            win32gui.SendMessageTimeout(hwnd, win32con.WM_KEYUP, vk, flags | (3 << 30), win32con.SMTO_ABORTIFHUNG, 150)
            return True
        except (OSError, pywintypes.error):
            return False

    def _press_key_default(self, key, press_duration):
        """Método padrão para pressionar tecla usando pynput"""
        try:
            if hasattr(key, 'char') and key.char:
                self.keyboard_controller.press(key.char)
            else:
                self.keyboard_controller.press(key)
            
            if press_duration > 0:
                self._stop_event.wait(press_duration)
            else:
                time.sleep(0.01)
            
            if hasattr(key, 'char') and key.char:
                self.keyboard_controller.release(key.char)
            else:
                self.keyboard_controller.release(key)
            return True
        except (OSError, ValueError, pywintypes.error):
            return False
    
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
