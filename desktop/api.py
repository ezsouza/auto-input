"""Commands exposed to the bundled React interface."""
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import webbrowser
from dataclasses import asdict
from http.client import HTTPException
from pathlib import Path

import webview
from pynput.keyboard import Key, Listener

from core.auto_clicker import AutoClicker
from core.auto_keyboard import AutoKeyboard
from core.profiles import ProfileStore
from core.updater import check_for_updates, validate_release
from core.window_manager import WindowManager, WindowTarget
from desktop.window_icons import window_icon
from desktop.monitor import MonitorBridge
from version import __version__, UPDATE_CHECK_ENABLED


def number(value, minimum, maximum):
    try:
        value = float(str(value).replace(",", "."))
    except ValueError:
        raise ValueError("NUMBER_RANGE") from None
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError("NUMBER_RANGE")
    return value


def count(value, minimum=0):
    try:
        value = int(str(value))
    except ValueError:
        raise ValueError("INVALID_COUNT") from None
    if value < minimum:
        raise ValueError("INVALID_COUNT")
    return value


def clean_areas(areas):
    for area in areas:
        if len(area) != 4 or not all(0 <= v <= 1 for v in area) or area[0] > area[2] or area[1] > area[3]:
            raise ValueError("INVALID_AREA")
    return areas


def display_target(target):
    return {**asdict(target), "icon": window_icon(target)} if target else None


def portable(settings):
    result = {}
    for name in ("mouse", "keyboard"):
        if name not in settings:
            continue
        row = dict(settings[name])
        if row.get("target") is not None:
            row["target"] = {k: row["target"][k] for k in ("title", "executable")}
        result[name] = row
    if not result:
        raise ValueError("INVALID_CONFIG")
    return result


class DesktopAPI:
    def __init__(self):
        self._wm = WindowManager(studio_pid=os.getpid())
        self._mouse = AutoClicker(self._wm)
        self._keyboard = AutoKeyboard(self._wm)
        self._profiles = ProfileStore()
        self._lock = threading.RLock()
        self._recording = False
        self._captured = None
        self._epoch = 0
        self._closed = False
        self._picker_cancel = None
        self._window = None
        self._listener = Listener(on_press=self._key)
        self._prefs = self._profiles.path.parent / "studio-preferences.json"
        self._appearance = {"theme": "system", "language": "pt-BR"}
        self._monitor = MonitorBridge(self)
        self._release = None
        self._last_run = {}
        self._update_lock = threading.Lock()
        self._update_shutdown = threading.Event()
        self._update_cache = self._prefs.with_name("studio-update.json")

    def _bind(self, window):
        self._window = window
        try:
            self._release = validate_release(json.loads(self._update_cache.read_text("utf-8")))
        except (OSError, ValueError, KeyError, TypeError):
            pass
        if UPDATE_CHECK_ENABLED:
            threading.Thread(target=self._watch_updates, daemon=True).start()
        self._listener.start()

    def _watch_updates(self):
        while not self._update_shutdown.is_set():
            result = self.update_info()
            delay = 900 if result["state"] == "unavailable" else 6 * 3600
            if self._update_shutdown.wait(delay):
                return

    def _close(self):
        with self._lock:
            self._closed = True
            self._update_shutdown.set()
            self.cancel_area()
            self.stop("all")
        self._listener.stop()
        if self._monitor._window is not None:
            self._monitor._window.destroy()

    def _key(self, key):
        with self._lock:
            if key == Key.esc and self._picker_cancel is not None:
                self.cancel_area()
            elif key == Key.f9:
                self.pause_all()
            elif key == Key.f8 and any(engine.control.paused.is_set() for engine in (self._mouse, self._keyboard)):
                self.resume_all()
            elif self._recording:
                self._captured = self._keyboard.encode_key(key)
                self._recording = False

    def boot(self):
        player = self._wm.find_roblox()
        base = Path(__file__).resolve().parents[1]
        with (base / "config/app_config.json").open(encoding="utf-8") as f:
            language = json.load(f).get("language", "pt-BR")
        prefs = {"language": language, "theme": "system"}
        if self._prefs.exists():
            try:
                prefs.update(json.loads(self._prefs.read_text("utf-8")))
            except (ValueError, OSError):
                pass
        self._appearance = prefs
        return {"version": __version__, "preferences": prefs, "profiles": self._profiles.catalog(),
                "target": display_target(player), "epoch": self._epoch}

    def preferences(self, language, theme):
        if language not in ("pt-BR", "en-US", "es-ES") or theme not in ("system", "light", "dark"):
            raise ValueError("INVALID_PREFS")
        self._prefs.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=self._prefs.parent, mode="w", delete=False, encoding="utf-8") as f:
            json.dump({"language": language, "theme": theme}, f)
        os.replace(f.name, self._prefs)
        self._appearance = {"language": language, "theme": theme}

    def open_monitor(self):
        self._monitor._enter_compact()

    def pause_all(self):
        with self._lock:
            self._epoch += 1
            self._recording = False
            self._captured = None
            for engine, armed in ((self._mouse, self._mouse.is_clicking), (self._keyboard, self._keyboard.is_running)):
                if armed:
                    engine.control.paused.set()
            return self.status()

    def resume_all(self):
        with self._lock:
            if not self._closed and not (self._release and self._release["required"]):
                for engine in (self._mouse, self._keyboard):
                    engine.control.paused.clear()
            return self.status()

    def _monitor_snapshot(self):
        with self._lock:
            def channel(engine, armed):
                state = engine.status
                if armed and engine.control.paused.is_set():
                    state = "user_paused"
                target = engine.target
                if not armed and state not in ("target_missing", "lock_interrupted", "input_blocked", "send_failed"):
                    state = "stopped"
                return {"state": state, "armed": armed, "target": target.title if target else ""}
            mouse = channel(self._mouse, self._mouse.is_clicking)
            keyboard = channel(self._keyboard, self._keyboard.is_running)
            return {"mouse": mouse, "keyboard": keyboard, **self._mouse.metrics(),
                    "sequences": self._keyboard.sequences, "preferences": self._appearance}

    def windows(self):
        return [display_target(w) for w in self._wm.get_all_windows()]

    def _target(self, target):
        if target is None:
            return None
        if "hwnd" in target:
            window = WindowTarget(target["hwnd"], target["pid"], target["title"], target["executable"])
        else:
            window = self._wm.restore_target(target)
        if not self._wm.get_window_hwnd(window):
            raise ValueError("TARGET_MISSING")
        return window

    def start(self, channel, row, epoch, confirm_lock=False):
        with self._lock:
            if self._closed or epoch != self._epoch:
                return self.status()
            if self._release and self._release["required"]:
                raise ValueError("UPDATE_REQUIRED")
            previous = {c: row for c, row in self._last_run.items()
                        if (self._mouse.is_clicking if c == "mouse" else self._keyboard.is_running)}
            if not previous:
                self._monitor._dismissed = False
            focus_target = None
            if channel == "both":
                start_mouse = not self._mouse.is_clicking
                start_keys = not self._keyboard.is_running
                if not start_mouse and not start_keys:
                    return self.status()
                mouse = self._prepare_mouse(row["mouse"], confirm_lock) if start_mouse else None
                if start_keys:
                    keys, keyboard = self._prepare_keyboard(row["keyboard"])
                if start_mouse:
                    focus_target = self._start_mouse(mouse)
                try:
                    if start_keys:
                        self._keyboard.set_keys_sequence(keys)
                        self._keyboard.start(**keyboard)
                except Exception:
                    if start_mouse:
                        self._mouse.stop()
                    raise
                if start_mouse:
                    previous["mouse"] = row["mouse"]
                if start_keys:
                    previous["keyboard"] = row["keyboard"]
            elif channel == "mouse":
                focus_target = self._start_mouse(self._prepare_mouse(row, confirm_lock))
                previous.setdefault(channel, row)
            elif channel == "keyboard":
                if not self._keyboard.is_running:
                    keys, settings = self._prepare_keyboard(row)
                    self._keyboard.set_keys_sequence(keys)
                    self._keyboard.start(**settings)
                previous.setdefault(channel, row)
            else:
                raise ValueError("INVALID_CONFIG")
            self._last_run = previous
            if focus_target and self._wm.is_window_active(focus_target):
                self._monitor._enter_compact()
            else:
                self._monitor._sync_visibility()
            return self.status()

    def _prepare_mouse(self, row, confirm_lock):
        target = self._target(row.get("target"))
        mode = row.get("mode", "custom")
        interval, total, pause, kind = 0.1, 0, None, "single"
        if mode == "total":
            total = count(row["total_count"], 1)
        elif mode == "custom":
            interval = number(row["interval"], 0.01, 5)
            total = count(row["repeat"], int(bool(row["repeat_batches"])))
            if row["repeat_batches"]:
                pause = number(row["batch_pause"], 0.000001, threading.TIMEOUT_MAX)
            kind = row["click_type"]
        elif mode != "continuous":
            raise ValueError("INVALID_CONFIG")
        areas = clean_areas(row.get("areas", []))
        lock_cursor = row.get("lock_cursor") is True
        if lock_cursor and not (confirm_lock is True and areas and target and self._listener.is_alive()):
            raise ValueError("LOCK_CONFIRM")
        return dict(interval=interval, button=row["button"], click_type=kind, count=total, target_window=target,
                    batch_pause=pause, areas=areas, lock_cursor=lock_cursor)

    def _start_mouse(self, settings):
        target = settings["target_window"]
        focus_target = target if target and (target.is_roblox or settings["lock_cursor"]) else None
        if focus_target:
            self._wm.focus_window(target.hwnd)
        if self._mouse.start(**settings):
            return focus_target

    def _prepare_keyboard(self, row):
        target = self._target(row.get("target"))
        keys = [self._keyboard.decode_key(k) for k in row["keys"]]
        if not keys:
            raise ValueError("EMPTY_KEYS")
        return keys, dict(interval=number(row["interval"], .01, 5), count=count(row["repeat"]),
                          use_custom_press=bool(row["use_custom_press"]),
                          press_duration=number(row["press_duration"], .1, 10), target_window=target)

    def stop(self, channel):
        with self._lock:
            self._epoch += 1
            if channel in ("all", "mouse"):
                self._mouse.stop()
                self._mouse.control.paused.clear()
            if channel in ("all", "keyboard"):
                self._keyboard.stop()
                self._keyboard.control.paused.clear()
            self._recording = False
            self._captured = None
            return self.status()

    def status(self):
        with self._lock:
            key, self._captured = self._captured, None
            view = self._monitor_snapshot()
            return {"mouse": view["mouse"]["armed"], "keyboard": view["keyboard"]["armed"],
                    "status": view["mouse"]["state"], "keyboard_status": view["keyboard"]["state"],
                    "capture": self._recording, "key": key, "epoch": self._epoch, "release": self._release}

    def capture(self, enabled):
        with self._lock:
            self._captured = None
            self._recording = bool(enabled)

    def cancel_area(self):
        with self._lock:
            if self._picker_cancel is not None:
                self._picker_cancel.touch()

    def pick_area(self, target, areas, hint, cancel_label="Esc"):
        with tempfile.TemporaryDirectory() as folder:
            exchange = Path(folder) / "area.json"
            cancel = exchange.with_suffix(".cancel")
            with self._lock:
                if self._closed or self._picker_cancel is not None:
                    return None
                self._picker_cancel = cancel
                self._wm.picking_area = True
            try:
                window = self._target(target)
                if not window:
                    raise ValueError("PICK_TARGET")
                self.stop("mouse")
                exchange.write_text(json.dumps([asdict(window), clean_areas(areas), hint, cancel_label]), "utf-8")
                self._wm.focus_window(window.hwnd)
                cmd = [sys.executable]
                if not getattr(sys, "frozen", False):
                    cmd.append(str(Path(__file__).resolve().parents[1] / "main.py"))
                process = subprocess.run([*cmd, "--pick-area", str(exchange)])
                if cancel.exists():
                    return None
                if process.returncode:
                    raise ValueError("PICK_FAILED")
                result = json.loads(exchange.read_text("utf-8"))
                if result.get("error"):
                    raise ValueError(result["error"])
                return result["area"]
            except OSError:
                raise ValueError("PICK_FAILED") from None
            finally:
                with self._lock:
                    self._picker_cancel = None
                    self._wm.picking_area = False

    def _restore(self, settings, stop=True):
        for name in ("mouse", "keyboard"):
            if name not in settings:
                continue
            row = settings[name]
            if not isinstance(row, dict):
                raise ValueError("INVALID_CONFIG")
            if row.get("target"):
                row["target"] = display_target(self._wm.restore_target(row["target"]))
        if "keyboard" in settings:
            for k in settings["keyboard"].get("keys", []):
                self._keyboard.decode_key(k)
        if "mouse" in settings:
            row = settings["mouse"]
            if clean_areas(row.get("areas", [])) and not row.get("target"):
                raise ValueError("PICK_TARGET")
        if not any(k in settings for k in ("mouse", "keyboard")):
            raise ValueError("INVALID_CONFIG")
        if stop:
            self.stop("all" if "mouse" in settings and "keyboard" in settings else
                      "mouse" if "mouse" in settings else "keyboard")
        return settings

    def load_profile(self, name):
        return self._restore(self._profiles.load(name))

    def inspect_profile(self, name):
        return self._restore(self._profiles.load(name), stop=False)

    def rename_profile(self, name, revision, new_name):
        self._profiles.rename(name, revision, new_name)
        return self._profiles.catalog()

    def update_profile(self, name, revision, settings, channels_only=False):
        if channels_only:
            self._profiles.update_channels(name, revision, portable(settings))
        else:
            self._profiles.update(name, revision, portable(settings))
        return self._profiles.catalog()

    def delete_profile(self, name, revision):
        self._profiles.delete(name, revision)
        return self._profiles.catalog()

    def profile_catalog(self):
        return self._profiles.catalog()

    def save_profile(self, name, settings, overwrite):
        try:
            self._profiles.save(name, portable(settings), overwrite=overwrite)
        except FileExistsError:
            return {"exists": True}
        return {"profiles": self._profiles.catalog()}

    def import_config(self):
        paths = self._window.create_file_dialog(webview.FileDialog.OPEN, file_types=("JSON (*.json)",))
        if paths:
            try:
                payload = json.loads(Path(paths[0]).read_text("utf-8-sig"))
                if not isinstance(payload, dict):
                    raise ValueError("Invalid JSON object")
                return self._restore(payload)
            except (ValueError, KeyError, TypeError, OSError) as exc:
                raise ValueError("IMPORT_FAILED") from exc

    def export_config(self, settings):
        path = self._window.create_file_dialog(webview.FileDialog.SAVE, save_filename="AutoInput.json",
                                                file_types=("JSON (*.json)",))
        if path:
            Path(path if isinstance(path, str) else path[0]).write_text(
                json.dumps(portable(settings), ensure_ascii=False, indent=2), encoding="utf-8")
            return True

    def update_info(self):
        with self._update_lock:
            try:
                release = check_for_updates()
            except (OSError, ValueError, KeyError, TypeError, HTTPException):
                return {"state": "unavailable", "release": self._release}
            with self._lock:
                if not self._closed:
                    self._release = release
                    if release and release["required"] and (self._mouse.is_clicking or self._keyboard.is_running):
                        self.stop("all")
                    try:
                        if release:
                            self._update_cache.parent.mkdir(parents=True, exist_ok=True)
                            with tempfile.NamedTemporaryFile(dir=self._update_cache.parent, mode="w",
                                                             encoding="utf-8", delete=False) as f:
                                json.dump(release, f)
                            os.replace(f.name, self._update_cache)
                        else:
                            self._update_cache.unlink(missing_ok=True)
                    except OSError:
                        pass
            return {"state": "available" if release else "current", "release": release}

    def open_release(self):
        release = self._release
        if release:
            webbrowser.open(release["download_url"])

    def fullscreen(self):
        self._window.toggle_fullscreen()
