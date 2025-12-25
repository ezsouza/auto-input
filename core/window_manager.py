"""
Window Manager - Gerenciamento de janelas do sistema
Responsável por capturar, filtrar e manipular janelas
"""
import pygetwindow as gw
import win32gui
import win32con
import win32ui
from PIL import Image


class WindowManager:
    """Gerencia janelas do sistema operacional"""
    
    def __init__(self):
        self.window_list = []
    
    def get_all_windows(self):
        """Retorna lista de todas as janelas disponíveis"""
        try:
            windows = gw.getAllWindows()
            valid_windows = [w for w in windows if self.is_valid_window(w)]
            valid_windows.sort(key=lambda w: w.title.lower())
            return valid_windows
        except Exception as e:
            print(f"Erro ao carregar janelas: {e}")
            return []
    
    def is_valid_window(self, window):
        """Verifica se a janela é um aplicativo válido para exibir"""
        try:
            ignore_titles = [
                'AutoInput',
                'Selecionar Janela',
                'QA OSD',
                'RZMONITOR',
                'Windows Input Experience',
                'Windows Shell Experience',
                'Microsoft Text Input Application',
                'Windows Default Lock Screen',
                'Program Manager',
                'MSCTFIME UI',
                'Default IME',
                'Cortana',
            ]
            
            title = window.title.strip()
            if not title:
                return False
            
            for ignore in ignore_titles:
                if ignore.lower() in title.lower():
                    return False
            
            if window.width < 100 or window.height < 100:
                return False
            
            if not hasattr(window, '_hWnd') or window._hWnd is None:
                return False
            
            hwnd = window._hWnd
            
            if not win32gui.IsWindowVisible(hwnd):
                return False
            
            style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
            ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            
            if ex_style & win32con.WS_EX_TOOLWINDOW:
                return False
            
            if not (style & win32con.WS_CAPTION):
                return False
            
            if win32gui.GetParent(hwnd) != 0:
                return False
            
            return True
        except:
            return False
    
    def is_window_active(self, target_window):
        """Verifica se a janela alvo existe"""
        if target_window is None:
            return True
        
        try:
            all_windows = gw.getAllWindows()
            for window in all_windows:
                if window.title == target_window.title:
                    return True
        except:
            pass
        return False
    
    def get_window_hwnd(self, window):
        """Obtém o handle (HWND) da janela"""
        if window is None:
            return None
        try:
            if hasattr(window, '_hWnd'):
                return window._hWnd
            hwnd = win32gui.FindWindow(None, window.title)
            return hwnd if hwnd else None
        except:
            return None
    
    def focus_window(self, hwnd):
        """Foca na janela alvo"""
        if hwnd is None:
            return
        try:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            
            win32gui.SetForegroundWindow(hwnd)
            import time
            time.sleep(0.05)
        except:
            pass
    
    def get_window_thumbnail(self, hwnd):
        """Captura um screenshot em miniatura da janela"""
        try:
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                return None
            
            max_size = 200
            if width > max_size or height > max_size:
                scale = min(max_size / width, max_size / height)
                width = int(width * scale)
                height = int(height * scale)
            
            hwndDC = win32gui.GetWindowDC(hwnd)
            mfcDC = win32ui.CreateDCFromHandle(hwndDC)
            saveDC = mfcDC.CreateCompatibleDC()
            
            saveBitMap = win32ui.CreateBitmap()
            saveBitMap.CreateCompatibleBitmap(mfcDC, width, height)
            saveDC.SelectObject(saveBitMap)
            
            result = saveDC.BitBlt((0, 0), (width, height), mfcDC, (0, 0), win32con.SRCCOPY)
            
            bmpinfo = saveBitMap.GetInfo()
            bmpstr = saveBitMap.GetBitmapBits(True)
            img = Image.frombuffer('RGB', (bmpinfo['bmWidth'], bmpinfo['bmHeight']), bmpstr, 'raw', 'BGRX', 0, 1)
            
            img.thumbnail((150, 100), Image.Resampling.LANCZOS)
            
            win32gui.DeleteObject(saveBitMap.GetHandle())
            saveDC.DeleteDC()
            mfcDC.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwndDC)
            
            return img
        except:
            return None
