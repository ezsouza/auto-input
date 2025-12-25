"""
Auto Clicker - Funcionalidade de clique automático do mouse
Gerencia a lógica de cliques automáticos
"""
import threading
import time
from pynput.mouse import Button, Controller as MouseController
import win32api
import win32con


class AutoClicker:
    """Gerencia funcionalidade de auto clicker"""
    
    def __init__(self, window_manager):
        self.window_manager = window_manager
        self.mouse_controller = MouseController()
        self.is_clicking = False
        self.click_thread = None
        self.selected_window = None
        
    def start(self, interval, button, click_type, count, target_window=None):
        """Inicia o auto clicker"""
        if self.is_clicking:
            return False
        
        self.selected_window = target_window
        self.is_clicking = True
        self.click_thread = threading.Thread(
            target=self._auto_click_loop,
            args=(interval, button, click_type, count),
            daemon=True
        )
        self.click_thread.start()
        return True
    
    def stop(self):
        """Para o auto clicker"""
        self.is_clicking = False
        if self.click_thread:
            self.click_thread.join(timeout=1.0)
    
    def _auto_click_loop(self, interval, button, click_type, count):
        """Loop principal do auto clicker"""
        hwnd = self.window_manager.get_window_hwnd(self.selected_window)
        clicks = 2 if click_type == "double" else 1
        
        button_map = {
            "left": Button.left,
            "right": Button.right,
            "middle": Button.middle
        }
        mouse_button = button_map.get(button, Button.left)
        
        executed = 0
        while self.is_clicking:
            if count > 0 and executed >= count:
                break
            
            if self.window_manager.is_window_active(self.selected_window):
                self._send_click(hwnd, mouse_button, clicks)
                executed += 1
            
            time.sleep(interval)
        
        self.is_clicking = False
    
    def _send_click(self, hwnd, button, click_type):
        """Envia clique para a janela"""
        if hwnd is None:
            self.mouse_controller.click(button, click_type)
            return
        
        try:
            pos = self.mouse_controller.position
            rect = win32api.GetWindowRect(hwnd)
            x = pos[0] - rect[0]
            y = pos[1] - rect[1]
            
            lParam = win32api.MAKELONG(x, y)
            
            if button == Button.left:
                msg_down = win32con.WM_LBUTTONDOWN
                msg_up = win32con.WM_LBUTTONUP
                wParam = win32con.MK_LBUTTON
            elif button == Button.right:
                msg_down = win32con.WM_RBUTTONDOWN
                msg_up = win32con.WM_RBUTTONUP
                wParam = win32con.MK_RBUTTON
            else:
                msg_down = win32con.WM_MBUTTONDOWN
                msg_up = win32con.WM_MBUTTONUP
                wParam = win32con.MK_MBUTTON
            
            for _ in range(click_type):
                win32api.SendMessage(hwnd, msg_down, wParam, lParam)
                time.sleep(0.01)
                win32api.SendMessage(hwnd, msg_up, 0, lParam)
                time.sleep(0.01)
        except Exception as e:
            self.mouse_controller.click(button, click_type)
