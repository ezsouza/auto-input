"""
Auto Keyboard - Funcionalidade de pressionamento automático de teclas
Gerencia a lógica de automação de teclado
"""
import threading
import time
import ctypes
from pynput.keyboard import Key, Controller as KeyboardController
import win32api
import win32con


class AutoKeyboard:
    """Gerencia funcionalidade de auto keyboard"""
    
    def __init__(self, window_manager):
        self.window_manager = window_manager
        self.keyboard_controller = KeyboardController()
        self.is_running = False
        self.keyboard_thread = None
        self.selected_window = None
        self.keys_sequence = []
        
    def set_keys_sequence(self, keys_list):
        """Define a sequência de teclas a serem pressionadas"""
        self.keys_sequence = keys_list
    
    def start(self, interval, count, use_custom_press=False, press_duration=0, target_window=None):
        """Inicia o auto keyboard"""
        if self.is_running or not self.keys_sequence:
            return False
        
        self.selected_window = target_window
        self.is_running = True
        self.keyboard_thread = threading.Thread(
            target=self._auto_keyboard_loop,
            args=(interval, count, use_custom_press, press_duration),
            daemon=True
        )
        self.keyboard_thread.start()
        return True
    
    def stop(self):
        """Para o auto keyboard"""
        self.is_running = False
        if self.keyboard_thread:
            self.keyboard_thread.join(timeout=1.0)
    
    def _auto_keyboard_loop(self, interval, count, use_custom_press, press_duration):
        """Loop principal do auto keyboard"""
        hwnd = self.window_manager.get_window_hwnd(self.selected_window)
        press_time = press_duration if use_custom_press else 0
        
        executed = 0
        while self.is_running:
            if count > 0 and executed >= count:
                break
            
            if self.window_manager.is_window_active(self.selected_window):
                for key in self.keys_sequence:
                    if not self.is_running:
                        break
                    
                    if not self.window_manager.is_window_active(self.selected_window):
                        break
                    
                    self._send_key(hwnd, key, press_time)
                    time.sleep(interval)
                
                executed += 1
            else:
                time.sleep(0.1)
        
        self.is_running = False
    
    def _send_key(self, hwnd, key, press_duration):
        """Envia tecla para a janela"""
        if hwnd is None:
            self._press_key_default(key, press_duration)
            return
        
        try:
            self.window_manager.focus_window(hwnd)
            
            vk_code = self._get_virtual_key_code(key)
            
            if vk_code is not None:
                success = self._send_key_with_sendinput(vk_code, press_duration)
                
                if not success:
                    self._press_key_default(key, press_duration)
            else:
                self._press_key_default(key, press_duration)
        except Exception as e:
            self._press_key_default(key, press_duration)
    
    def _press_key_default(self, key, press_duration):
        """Método padrão para pressionar tecla usando pynput"""
        try:
            if hasattr(key, 'char') and key.char:
                self.keyboard_controller.press(key.char)
            else:
                self.keyboard_controller.press(key)
            
            if press_duration > 0:
                time.sleep(press_duration)
            else:
                time.sleep(0.01)
            
            if hasattr(key, 'char') and key.char:
                self.keyboard_controller.release(key.char)
            else:
                self.keyboard_controller.release(key)
        except:
            pass
    
    def _get_virtual_key_code(self, key):
        """Obtém o código virtual da tecla"""
        vk_code = None
        
        if hasattr(key, 'char') and key.char:
            char_upper = key.char.upper()
            vk_code = win32api.VkKeyScan(char_upper)
            if vk_code == -1:
                vk_code = ord(char_upper)
        elif hasattr(key, 'vk'):
            vk_code = key.vk
        else:
            key_map = {
                Key.space: win32con.VK_SPACE,
                Key.enter: win32con.VK_RETURN,
                Key.tab: win32con.VK_TAB,
                Key.backspace: win32con.VK_BACK,
                Key.esc: win32con.VK_ESCAPE,
                Key.shift: win32con.VK_SHIFT,
                Key.ctrl: win32con.VK_CONTROL,
                Key.alt: win32con.VK_MENU,
                Key.up: win32con.VK_UP,
                Key.down: win32con.VK_DOWN,
                Key.left: win32con.VK_LEFT,
                Key.right: win32con.VK_RIGHT,
            }
            vk_code = key_map.get(key)
        
        if vk_code is not None:
            vk_code = vk_code & 0xFF
        
        return vk_code
    
    def _send_key_with_sendinput(self, vk_code, press_duration):
        """Envia tecla usando SendInput (funciona em jogos)"""
        try:
            PUL = ctypes.POINTER(ctypes.c_ulong)
            
            class KeyBdInput(ctypes.Structure):
                _fields_ = [("wVk", ctypes.c_ushort),
                           ("wScan", ctypes.c_ushort),
                           ("dwFlags", ctypes.c_ulong),
                           ("time", ctypes.c_ulong),
                           ("dwExtraInfo", PUL)]
            
            class HardwareInput(ctypes.Structure):
                _fields_ = [("uMsg", ctypes.c_ulong),
                           ("wParamL", ctypes.c_short),
                           ("wParamH", ctypes.c_ushort)]
            
            class MouseInput(ctypes.Structure):
                _fields_ = [("dx", ctypes.c_long),
                           ("dy", ctypes.c_long),
                           ("mouseData", ctypes.c_ulong),
                           ("dwFlags", ctypes.c_ulong),
                           ("time", ctypes.c_ulong),
                           ("dwExtraInfo", PUL)]
            
            class Input_I(ctypes.Union):
                _fields_ = [("ki", KeyBdInput),
                           ("mi", MouseInput),
                           ("hi", HardwareInput)]
            
            class Input(ctypes.Structure):
                _fields_ = [("type", ctypes.c_ulong),
                           ("ii", Input_I)]
            
            INPUT_KEYBOARD = 1
            KEYEVENTF_KEYUP = 0x0002
            
            # Key down
            extra = ctypes.c_ulong(0)
            ii_ = Input_I()
            ii_.ki = KeyBdInput(vk_code, 0, 0, 0, ctypes.pointer(extra))
            x = Input(ctypes.c_ulong(INPUT_KEYBOARD), ii_)
            ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))
            
            if press_duration > 0:
                time.sleep(press_duration)
            else:
                time.sleep(0.01)
            
            # Key up
            extra = ctypes.c_ulong(0)
            ii_ = Input_I()
            ii_.ki = KeyBdInput(vk_code, 0, KEYEVENTF_KEYUP, 0, ctypes.pointer(extra))
            x = Input(ctypes.c_ulong(INPUT_KEYBOARD), ii_)
            ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))
            
            return True
        except:
            return False
    
    @staticmethod
    def get_key_name(key):
        """Retorna o nome da tecla para exibição"""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char
            else:
                return str(key).replace('Key.', '')
        except:
            return str(key)
