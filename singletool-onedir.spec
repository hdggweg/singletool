# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('assets', 'assets'), ('ui', 'ui')]
binaries = []
hiddenimports = ['clr', 'pythonnet', 'psutil', 'win32pdh', 'pystray', 'pystray._win32', 'webview.platforms.edgechromium', 'webview.platforms.winforms']

for pkg in ('webview', 'pythonnet', 'clr_loader', 'tzdata', 'pypinyin', 'zxingcpp', 'qrcode'):
    tmp_ret = collect_all(pkg)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += [m for m in tmp_ret[2] if '.tests' not in m and not m.endswith('.tests')]


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['customtkinter', 'tkinter', 'unittest', 'pydoc', 'doctest', 'qrcode.tests'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='singletool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    icon=['assets/app-icon.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='singletool-portable',
)
