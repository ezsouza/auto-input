"""Native Windows artwork for the desktop window picker."""
import clr
import win32con
import win32gui
import pywintypes
from core.window_manager import process_path

clr.AddReference("System.Drawing")
from System import Convert, Exception as DotNetError, IntPtr
from System.Drawing import Bitmap, Icon
from System.Drawing.Imaging import ImageFormat
from System.IO import MemoryStream


def _window_icon_handle(hwnd):
    for variant in (win32con.ICON_BIG, win32con.ICON_SMALL):
        _, handle = win32gui.SendMessageTimeout(
            hwnd, win32con.WM_GETICON, variant, 0, win32con.SMTO_ABORTIFHUNG, 75
        )
        if handle:
            return handle
    return (win32gui.GetClassLong(hwnd, win32con.GCL_HICON)
            or win32gui.GetClassLong(hwnd, win32con.GCL_HICONSM))


def _png(icon):
    with icon, icon.ToBitmap() as source, Bitmap(source, 32, 32) as image, MemoryStream() as stream:
        image.Save(stream, ImageFormat.Png)
        return "data:image/png;base64," + Convert.ToBase64String(stream.ToArray())


def window_icon(target):
    if not target.hwnd:
        return None
    try:
        handle = _window_icon_handle(target.hwnd)
        if handle:
            # FromHandle borrows the icon owned by the window.
            return _png(Icon.FromHandle(IntPtr(handle)))
    except (OSError, pywintypes.error, DotNetError):
        pass

    try:
        icon = Icon.ExtractAssociatedIcon(process_path(target.pid))
        return _png(icon) if icon else None
    except (OSError, pywintypes.error, DotNetError):
        return None
