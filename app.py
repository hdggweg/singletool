"""singletool v2.0 — Apple-inspired & Frosted Glass Windows Desktop Workbench."""
import ctypes
import json
import sys
import threading
from pathlib import Path

import core
import theme
from backend_api import APP_VERSION, TOOLS, WorkbenchApi

__all__ = ['TOOLS', 'APP_VERSION', 'Workbench', 'main']


def resource_path(*parts):
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
    return base.joinpath(*parts)


def _resolve_hwnd(window):
    if sys.platform != 'win32':
        return 0
    try:
        native = getattr(window, 'native', None)
        if native is not None and hasattr(native, 'Handle'):
            handle = native.Handle
            return int(handle.ToInt64() if hasattr(handle, 'ToInt64') else int(handle))
    except Exception:
        pass
    try:
        return int(ctypes.windll.user32.FindWindowW(None, 'singletool') or 0)
    except Exception:
        return 0


def _apply_win32_chrome(hwnd, is_dark=False, apply_icon=False):
    if sys.platform != 'win32' or not hwnd:
        return
    # Windows 11 DWMWA_USE_IMMERSIVE_DARK_MODE (20, fallback 19)
    try:
        val = ctypes.c_int(1 if is_dark else 0)
        rc = ctypes.windll.dwmapi.DwmSetWindowAttribute(
            ctypes.c_void_p(hwnd), 20, ctypes.byref(val), ctypes.sizeof(val)
        )
        if rc != 0:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.c_void_p(hwnd), 19, ctypes.byref(val), ctypes.sizeof(val)
            )
    except Exception:
        pass

    if apply_icon:
        ico_path = resource_path('assets', 'app-icon.ico')
        if ico_path.exists():
            try:
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x0010
                LR_DEFAULTSIZE = 0x0040
                WM_SETICON = 0x0080
                user32 = ctypes.windll.user32
                hicon_big = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 64, 64, LR_LOADFROMFILE)
                hicon_sm = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                if not hicon_big:
                    hicon_big = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
                if hicon_big:
                    user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, 1, hicon_big)
                if hicon_sm:
                    user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, 0, hicon_sm)
            except Exception:
                pass


class Workbench:
    def __init__(self):
        saved = theme.load_theme_name(core.DATA / 'theme.json')
        theme.set_theme(saved)
        self.hwnd = 0
        self.api = WorkbenchApi(on_theme_applied=self._on_theme_changed)
        self.window = None

    def _on_theme_changed(self, pal):
        if self.hwnd:
            _apply_win32_chrome(self.hwnd, is_dark=(pal.get('appearance') == 'dark'), apply_icon=False)

    def _on_shown(self):
        self.hwnd = _resolve_hwnd(self.window)
        self.api.attach_window(self.window, self.hwnd)
        cur = theme.current()
        _apply_win32_chrome(self.hwnd, is_dark=(cur.get('appearance') == 'dark'), apply_icon=True)

    def _notify_close_guard(self, payload):
        win = self.window
        if win is None or self.api.force_close:
            return
        try:
            win.evaluate_js(f'window.__handleCloseGuard && window.__handleCloseGuard({payload})')
        except Exception:
            # Window/WebView2 may already be disposed during shutdown.
            pass

    def _on_closing(self):
        if self.api.force_close:
            return True
        guard = self.api.close_guard_reason()
        if guard is None:
            if self.api.speed_running and self.api.speed_stop_event is not None:
                self.api.speed_stop_event.set()
            if self.api.lottery_roll.busy:
                self.api.lottery_roll.cancel()
            return True
        payload = json.dumps(guard, ensure_ascii=False)
        threading.Thread(
            target=self._notify_close_guard,
            args=(payload,),
            daemon=True,
        ).start()
        return False

    def mainloop(self, on_ready=None, hidden=False):
        import webview

        cur = theme.current()
        index_file = resource_path('ui', 'index.html')
        self.window = webview.create_window(
            title='singletool',
            url=index_file.as_uri(),
            js_api=self.api,
            width=1180,
            height=820,
            min_size=(480, 380),
            background_color=cur.get('win_bg', '#ffffff'),
            text_select=False,
            hidden=hidden,
        )
        self.api.attach_window(self.window)
        self.window.events.shown += self._on_shown
        self.window.events.closing += self._on_closing
        webview_gui = 'edgechromium' if sys.platform == 'win32' else None
        webview.start(on_ready, self.window, gui=webview_gui, debug=False)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--hosts-worker':
        core.hosts_worker(sys.argv[2])
        return
    Workbench().mainloop()


if __name__ == '__main__':
    main()
