"""Constrain the system pointer to the current click area for one run."""
import ctypes
from ctypes.wintypes import BOOL, RECT

import win32api
import win32con
import win32gui


_user32 = ctypes.WinDLL("user32", use_last_error=True)
_clip_cursor = _user32.ClipCursor
_clip_cursor.argtypes = (ctypes.POINTER(RECT),)
_clip_cursor.restype = BOOL
_set_dpi_context = _user32.SetThreadDpiAwarenessContext
_set_dpi_context.argtypes = (ctypes.c_void_p,)
_set_dpi_context.restype = ctypes.c_void_p


def _set_clip(bounds):
    rect = ctypes.byref(RECT(*bounds)) if bounds is not None else None
    if not _clip_cursor(rect):
        raise ctypes.WinError(ctypes.get_last_error())


class CursorAreaLock:
    def __init__(self, manager, target):
        self.manager = manager
        self.target = target
        self.bounds = None
        # Match the per-monitor coordinates used by the area picker.
        self.previous_dpi = _set_dpi_context(-4)

    def update(self, area):
        if not self.manager.is_window_active(self.target):
            raise OSError("Target lost focus")
        hwnd = self.target.hwnd
        _, _, width, height = win32gui.GetClientRect(hwnd)
        if width <= 0 or height <= 0:
            raise OSError("Empty window")
        left, top, right, bottom = area
        origin_x, origin_y = win32gui.ClientToScreen(hwnd, (0, 0))
        bounds = (origin_x + round(left * (width - 1)), origin_y + round(top * (height - 1)),
                  origin_x + round(right * (width - 1)) + 1, origin_y + round(bottom * (height - 1)) + 1)
        if bounds != self.bounds:
            if not win32api.MonitorFromRect(bounds, win32con.MONITOR_DEFAULTTONULL):
                raise OSError("Area outside the desktop")
            _set_clip(bounds)
            self.bounds = bounds

    def unclip(self):
        if self.bounds is not None:
            _set_clip(None)
            self.bounds = None

    def release(self):
        try:
            self.unclip()
        finally:
            if self.previous_dpi:
                _set_dpi_context(self.previous_dpi)
