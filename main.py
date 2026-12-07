"""AutoInput Studio — Windows desktop entry point."""
import sys
from pathlib import Path


def _base_dir():
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def restrict_navigation(window):
    # Only the bundled document may access the native automation bridge.
    control = window.native.webview
    control.AllowExternalDrop = False

    initial_document = True

    def local_document_only(sender, event):
        nonlocal initial_document
        uri = str(event.Uri)
        if initial_document and (uri == "about:blank" or uri.startswith("data:text/html;")):
            initial_document = False
        else:
            event.Cancel = True

    control.NavigationStarting += local_document_only


def main():
    if sys.argv[1:2] == ["--pick-area"]:
        import ctypes
        from desktop.picker import run_picker
        ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
        run_picker(sys.argv[2])
        return

    import webview
    from desktop.api import DesktopAPI
    html = _base_dir() / "frontend/dist/index.html"
    if not html.is_file():
        raise SystemExit("Compile a interface com npm --prefix frontend ci e npm --prefix frontend run build.")
    api = DesktopAPI()
    webview.settings["ALLOW_FILE_URLS"] = False
    window = webview.create_window("AutoInput Studio", html=html.read_text("utf-8"), js_api=api,
                                   width=1180, height=820, min_size=(740, 540), background_color="#f5f6f2")
    window.events.before_show += restrict_navigation
    api._monitor._attach(window, html.with_name("monitor.html").read_text("utf-8"), restrict_navigation)
    api._bind(window)
    window.events.closed += api._close
    icon = _base_dir() / ("assets/app.ico" if getattr(sys, "frozen", False) else "packaging/assets/app.ico")
    webview.start(gui="edgechromium", icon=str(icon))


if __name__ == "__main__":
    main()
