import json
from pathlib import Path
import time
import logging

from core.window_manager import WindowManager, WindowTarget
from desktop.area_overlay import select_rectangle


def run_picker(path):
    path = Path(path)
    try:
        result = _select(path)
    except Exception:
        logging.exception("Window area picker failed")
        result = {"error": "PICK_FAILED"}
    path.write_text(json.dumps(result), "utf-8")


def _select(path):
    target, areas, hint, cancel_label = json.loads(path.read_text("utf-8"))
    cancel = path.with_suffix(".cancel")
    target = WindowTarget(**target)
    wm = WindowManager()
    end = time.monotonic() + 20
    while True:
        if cancel.exists():
            return {"area": None}
        hwnd = wm.get_window_hwnd(target)
        if not hwnd:
            return {"error": "PICK_CLOSED"}
        if wm.is_window_active(target):
            break
        if time.monotonic() >= end:
            return {"error": "PICK_FOCUS"}
        time.sleep(.05)
    return select_rectangle(wm, target, areas, hint, cancel_label, cancel)
