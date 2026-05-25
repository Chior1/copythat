# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
运行: pyinstaller CopyThat.spec
"""

import sys
from pathlib import Path

# 数据文件：前端 HTML 界面
ui_html = (str(Path("src/ui/index.html")), "src/ui")

a = Analysis(
    ["src/main.py"],
    pathex=[],
    binaries=[],
    datas=[ui_html],
    hiddenimports=[
        # pywebview 及其依赖
        "webview",
        "webview.platforms.winforms",
        "webview.platforms.edgechromium",
        "webview.platforms.cef",
        "webview.js.css",
        # pystray 及其依赖
        "pystray",
        "pystray._win32",
        "pystray._util",
        "PIL",
        "PIL.Image",
        "PIL.ImageDraw",
        # 剪贴板相关
        "pyperclip",
        "PIL.ImageGrab",
        # 键盘
        "keyboard",
        "keyboard._winkeyboard",
        # 其他依赖
        "clr_loader",
        "pythonnet",
        "bottle",
        "json",
        "email",
        "html",
        "http",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
        "numpy",
        "pandas",
        "scipy",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="CopyThat",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,       # 无控制台窗口
    icon=None,           # 后续可添加自定义图标
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
