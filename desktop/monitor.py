"""Always-on-top run monitor with a read-only telemetry view and quick controls."""
import time
import win32con
import win32gui
import webview
from core.input_history import InputHistory


class MonitorBridge:
    def __init__(self, studio):
        self._studio = studio
        self._window = None
        self._hwnd = None
        self._main_hwnd = None
        self._dismissed = False
        self._explicit = False

    def snapshot(self):
        snapshot = self._studio._monitor_snapshot()
        release = self._studio._release
        snapshot["requiredUpdate"] = release["version"] if release and release["required"] else None
        snapshot["availableUpdate"] = release["version"] if release else None
        last = self._studio._last_run
        snapshot["canRestart"] = bool(last) and not snapshot["requiredUpdate"]
        snapshot["restartLocksCursor"] = bool(last.get("mouse", {}).get("lock_cursor"))
        now = time.monotonic()
        now_ms = now * 1000
        tick = int(now_ms / InputHistory.STEP_MS)
        snapshot["pulse"] = {
            "step": InputHistory.STEP_MS, "phase": now_ms % InputHistory.STEP_MS,
            "mouse": self._studio._mouse.history.bins(tick),
            "keyboard": self._studio._keyboard.history.bins(tick),
        }
        for name, engine in (("mouse", self._studio._mouse), ("keyboard", self._studio._keyboard)):
            timing = engine.history.timing(now)
            snapshot["pulse"][name + "Pauses"] = timing.pop("pauses")
            snapshot[name]["timing"] = timing
        return snapshot

    def stop_all(self):
        self._studio.stop("all")
        return self.snapshot()

    def pause_all(self):
        self._studio.pause_all()
        return self.snapshot()

    def resume_all(self):
        self._studio.resume_all()
        return self.snapshot()

    def restart(self, confirm_lock=False):
        studio = self._studio
        with studio._lock:
            last = studio._last_run
            if last and not studio._mouse.is_clicking and not studio._keyboard.is_running:
                channel = "both" if len(last) == 2 else next(iter(last))
                studio.start(channel, last if channel == "both" else last[channel], studio._epoch, confirm_lock)
            return self.snapshot()

    def edit(self, channel):
        if channel not in ("mouse", "keyboard"):
            return
        self._studio.stop(channel)
        self.open_studio()
        self._studio._window.evaluate_js(
            f"window.dispatchEvent(new CustomEvent('studio-edit', {{detail: '{channel}'}}))")

    def dismiss(self):
        self._dismissed = True
        if self._hwnd:
            win32gui.ShowWindow(self._hwnd, win32con.SW_HIDE)

    def open_studio(self):
        self._studio._window.restore()
        self._studio._window.show()

    def _enter_compact(self):
        self._explicit = True
        self._dismissed = False
        if self._main_hwnd and not win32gui.IsIconic(self._main_hwnd):
            win32gui.ShowWindow(self._main_hwnd, win32con.SW_SHOWMINNOACTIVE)
        self._sync_visibility()

    def _sync_visibility(self):
        if not self._main_hwnd or not self._hwnd or self._studio._closed:
            return
        visible = win32gui.IsWindowVisible(self._hwnd)
        if not win32gui.IsIconic(self._main_hwnd):
            self._explicit = False
            self._dismissed = False
            if visible:
                win32gui.ShowWindow(self._hwnd, win32con.SW_HIDE)
        elif not visible and not self._dismissed and (
            self._explicit or self._studio._mouse.is_clicking or self._studio._keyboard.is_running
        ):
            win32gui.ShowWindow(self._hwnd, win32con.SW_SHOWNOACTIVATE)

    def _attach(self, main, html, restrict_navigation):
        window = self._window = webview.create_window(
            "AutoInput Studio · Monitor", html=html, js_api=self,
            width=394, height=354, min_size=(320, 320), resizable=False,
            frameless=True, easy_drag=False, on_top=True, hidden=True, focus=False,
            background_color="#242528",
        )
        def prepare():
            from System.Windows.Forms import Screen
            from System.Drawing import Point
            form = window.native
            area = Screen.FromHandle(main.native.Handle).WorkingArea
            form.Location = Point(max(area.Left, area.Right - form.Width - 16),
                                  max(area.Top, area.Bottom - form.Height - 16))
            self._hwnd = form.Handle.ToInt64()
            style = win32gui.GetWindowLong(self._hwnd, win32con.GWL_EXSTYLE)
            win32gui.SetWindowLong(self._hwnd, win32con.GWL_EXSTYLE,
                                   (style | win32con.WS_EX_TOOLWINDOW) & ~win32con.WS_EX_APPWINDOW)
            restrict_navigation(window)

        def closing():
            if not self._studio._closed:
                self.dismiss()
                return False

        def watch_size():
            self._main_hwnd = main.native.Handle.ToInt64()
            main.native.Resize += lambda *_: self._sync_visibility()

        window.events.before_show += prepare
        window.events.closing += closing
        main.events.before_show += watch_size
