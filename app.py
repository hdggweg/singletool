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
        self._tray = None
        self._tray_exit = False

    def _start_tray(self):
        if self._tray is not None or sys.platform != 'win32':
            return
        try:
            import pystray
            from PIL import Image
            icon_path = resource_path('assets', 'app-icon.png')
            if not icon_path.exists():
                icon_path = resource_path('assets', 'app-icon.ico')
            img = Image.open(icon_path) if icon_path.exists() else Image.new('RGBA', (64, 64), (30, 32, 38, 255))

            def on_show(_icon=None, _item=None):
                if self.window is not None:
                    try:
                        self.window.show()
                    except Exception:
                        pass
                if self.hwnd:
                    try:
                        ctypes.windll.user32.ShowWindow(ctypes.c_void_p(self.hwnd), 9)
                        ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(self.hwnd))
                    except Exception:
                        pass

            def on_quit(_icon=None, _item=None):
                self._tray_exit = True
                self.api.force_close = True
                if self._tray is not None:
                    try:
                        self._tray.stop()
                    except Exception:
                        pass
                if self.api.speed_running and self.api.speed_stop_event is not None:
                    self.api.speed_stop_event.set()
                if self.api.lottery_roll.busy:
                    self.api.lottery_roll.cancel()
                if self.window is not None:
                    try:
                        self.window.destroy()
                    except Exception:
                        pass

            menu = pystray.Menu(
                pystray.MenuItem('显示 singletool', on_show, default=True),
                pystray.MenuItem('退出 singletool', on_quit),
            )
            self._tray = pystray.Icon('singletool', img, 'singletool', menu)
            threading.Thread(target=self._tray.run, daemon=True).start()
        except Exception:
            self._tray = None

    def _stop_tray(self):
        if self._tray is not None:
            try:
                self._tray.stop()
            except Exception:
                pass
            self._tray = None

    def _on_theme_changed(self, pal):
        if self.hwnd:
            _apply_win32_chrome(self.hwnd, is_dark=(pal.get('appearance') == 'dark'), apply_icon=False)

    def _on_shown(self):
        self.hwnd = _resolve_hwnd(self.window)
        self.api.attach_window(self.window, self.hwnd)
        cur = theme.current()
        _apply_win32_chrome(self.hwnd, is_dark=(cur.get('appearance') == 'dark'), apply_icon=True)
        self._start_tray()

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
        if self.api.force_close or self._tray_exit:
            self._stop_tray()
            return True
        if self._tray is not None and self.api.get_close_to_tray() and not self.api.has_blocking_tasks():
            try:
                if self.window is not None:
                    self.window.hide()
                if self.api.consume_tray_tip():
                    try:
                        self._tray.notify('已最小化到系统托盘，双击图标恢复，右键可退出', 'singletool')
                    except Exception:
                        pass
                return False
            except Exception:
                pass
        guard = self.api.close_guard_reason()
        if guard is None:
            self._stop_tray()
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
