"""
CopyThat 系统托盘模块
管理系统托盘图标、菜单和全局快捷键
"""
import os
import threading
import pystray
from PIL import Image, ImageDraw


def _create_icon_image():
    """生成托盘图标：淡蓝色圆角方块 + 白色剪贴板图案"""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 淡蓝色圆角背景
    draw.rounded_rectangle([6, 6, 58, 58], radius=14, fill="#4A90D9")

    # 白色剪贴板外框
    draw.rounded_rectangle([17, 12, 47, 50], radius=4, fill="white")

    # 蓝色内框（形成剪贴板图案）
    draw.rounded_rectangle([22, 17, 42, 45], radius=3, fill="#4A90D9")

    # 顶部折角
    draw.polygon([(36, 12), (47, 12), (36, 23)], fill="#D0E4F7")

    return img


class TrayManager:
    """系统托盘管理器"""

    def __init__(self, on_show=None, on_quit=None):
        self._on_show = on_show
        self._on_quit = on_quit
        self._icon = None

    def _create_menu(self):
        return pystray.Menu(
            pystray.MenuItem("打开面板", self._handle_show, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", self._handle_quit),
        )

    def _handle_show(self, icon=None, item=None):
        if self._on_show:
            self._on_show()

    def _handle_quit(self, icon=None, item=None):
        if self._on_quit:
            self._on_quit()
        self.stop()

    def run(self):
        """启动托盘图标（阻塞当前线程）"""
        self._icon = pystray.Icon(
            "CopyThat",
            _create_icon_image(),
            "CopyThat - 历史粘贴",
            menu=self._create_menu(),
        )
        self._icon.run()

    def stop(self):
        """停止托盘图标"""
        if self._icon:
            self._icon.stop()


class HotkeyListener:
    """全局快捷键监听器（Ctrl+Shift+V 呼出面板）"""

    def __init__(self, callback):
        self._callback = callback
        self._thread = None
        self._running = False

    def _listen(self):
        """使用 keyboard 库监听全局快捷键"""
        try:
            import keyboard
            keyboard.add_hotkey("ctrl+shift+v", self._callback)
            while self._running:
                keyboard.wait()
        except ImportError:
            # keyboard 库不可用时，静默降级（仅托盘可用）
            pass

    def start(self):
        """在后台线程中启动监听"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()

    def stop(self):
        """停止监听"""
        self._running = False
        try:
            import keyboard
            keyboard.unhook_all()
        except Exception:
            pass
