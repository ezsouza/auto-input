"""
Window Manager - Gerenciamento de janelas do sistema
Responsável por capturar, filtrar e manipular janelas
"""
from dataclasses import dataclass
from pathlib import PureWindowsPath
import pygetwindow as gw
import win32api
import win32process
import pywintypes
import win32gui
import win32con


@dataclass(frozen=True)
class WindowTarget:
    hwnd: int
    pid: int
    title: str
    executable: str

    @property
    def is_roblox(self):
        exe = self.executable.casefold()
        return exe == "robloxplayerbeta.exe" or (exe == "windows10universal.exe" and self.title.casefold() == "roblox")

    def profile(self):
        return {"title": self.title, "executable": self.executable}


def process_path(pid):
    process = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    try:
        return win32process.GetModuleFileNameEx(process, 0)
    finally:
        process.Close()


class WindowManager:
    def __init__(self, studio_pid=None):
        self.studio_pid = studio_pid
        self.picking_area = False

    def _studio_window(self, hwnd):
        if not self.studio_pid or not hwnd:
            return False
        # A WebView child can belong to a renderer process. Its native host
        # and the owners of Studio dialogs belong to the desktop process.
        return any(win32process.GetWindowThreadProcessId(root)[1] == self.studio_pid
                   for root in (hwnd, win32gui.GetAncestor(hwnd, win32con.GA_ROOT),
                                win32gui.GetAncestor(hwnd, win32con.GA_ROOTOWNER)) if root)

    def input_pause(self, target, *, mouse=False, follow_pointer=False):
        if self.picking_area:
            return "studio_protected"
        try:
            foreground = win32gui.GetForegroundWindow()
            if self._studio_window(foreground) or (target and self._studio_window(target.hwnd)):
                return "studio_protected"
            if mouse:
                hit = win32gui.WindowFromPoint(win32api.GetCursorPos())
                if self._studio_window(hit):
                    return "studio_protected"
                if not hit:
                    return "waiting_point"
            if not foreground or not self.is_window_active(target):
                return "waiting_focus"
            if mouse and target and follow_pointer and win32gui.GetAncestor(hit, win32con.GA_ROOT) != target.hwnd:
                return "waiting_point"
        except (OSError, pywintypes.error):
            return "waiting_focus"
        return None

    def get_all_windows(self):
        windows = []
        for window in gw.getAllWindows():
            if not self.is_valid_window(window):
                continue
            try:
                hwnd = window._hWnd
                pid = win32process.GetWindowThreadProcessId(hwnd)[1]
                name = ""
                try:
                    name = PureWindowsPath(process_path(pid)).name
                except (OSError, pywintypes.error):
                    pass
                windows.append(WindowTarget(hwnd, pid, window.title, name))
            except (OSError, pywintypes.error):
                continue
        return sorted(windows, key=lambda w: w.title.casefold())

    def find_roblox(self):
        players = [w for w in self.get_all_windows() if w.is_roblox]
        return players[0] if len(players) == 1 else None

    def restore_target(self, profile):
        if profile is None:
            return None
        wanted = WindowTarget(0, 0, profile["title"], profile["executable"])
        matches = [w for w in self.get_all_windows() if w.profile() == profile]
        return matches[0] if len(matches) == 1 else wanted

    def is_valid_window(self, window):
        """Verifica se a janela é um aplicativo válido para exibir"""
        try:
            ignore_titles = [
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
            
            if self._studio_window(hwnd) or not win32gui.IsWindowVisible(hwnd):
                return False
            
            style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
            ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            
            if ex_style & win32con.WS_EX_TOOLWINDOW:
                return False
            
            if style & win32con.WS_CHILD:
                return False
            
            if win32gui.GetParent(hwnd) != 0:
                return False
            
            return True
        except:
            return False
    
    def is_window_active(self, target_window):
        if target_window is None:
            return True
        hwnd = self.get_window_hwnd(target_window)
        return bool(hwnd and win32gui.GetForegroundWindow() == hwnd and not win32gui.IsIconic(hwnd))

    def get_window_hwnd(self, window):
        if window is None or not window.hwnd:
            return None
        try:
            if win32gui.IsWindow(window.hwnd) and win32process.GetWindowThreadProcessId(window.hwnd)[1] == window.pid:
                return window.hwnd
        except (OSError, pywintypes.error):
            pass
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
