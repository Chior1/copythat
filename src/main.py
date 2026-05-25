"""
CopyThat 主入口
组装所有模块并启动应用：剪贴板监听 + 系统托盘 + Webview 面板 + 全局快捷键
"""
import sys
import os
import io
import threading
import traceback
from datetime import datetime

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 日志文件（在 data 目录下）
from src.config import DATA_DIR
LOG_PATH = os.path.join(DATA_DIR, "app.log")


def log(msg):
    """写日志到文件和控制台"""
    now = datetime.now().strftime("%H:%M:%S")
    line = f"[{now}] {msg}"
    try:
        print(line, flush=True)
    except Exception:
        pass
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


from src.config import CLIPBOARD_POLL_INTERVAL
from src.data_manager import DataManager
from src.js_bridge import Bridge
from src.tray_manager import TrayManager, HotkeyListener


def main():
    log("===== CopyThat 启动 =====")

    # ---- 数据管理器 ----
    try:
        dm = DataManager(poll_interval=CLIPBOARD_POLL_INTERVAL)
        log("数据管理器初始化成功")
    except Exception as e:
        log(f"数据管理器初始化失败: {e}")
        return

    # ---- JS Bridge ----
    bridge = Bridge(dm)

    # ---- 剪贴板监听（后台线程） ----
    try:
        monitor_thread = threading.Thread(target=dm.start_monitoring, daemon=True)
        monitor_thread.start()
        log("剪贴板监听已启动")
    except Exception as e:
        log(f"剪贴板监听启动失败: {e}")

    # ---- 系统托盘 ----
    webview_app = None

    def on_show():
        if webview_app:
            try:
                webview_app.toggle()
                log("面板切换")
            except Exception as e:
                log(f"面板切换失败: {e}")

    def on_quit():
        log("用户点击退出")
        dm.stop_monitoring()
        try:
            hotkey.stop()
        except Exception:
            pass
        if webview_app and webview_app._window:
            try:
                webview_app._window.destroy()
            except Exception:
                pass

    tray = TrayManager(on_show=on_show, on_quit=on_quit)

    try:
        tray_thread = threading.Thread(target=tray.run, daemon=True)
        tray_thread.start()
        log("系统托盘已启动")
    except Exception as e:
        log(f"系统托盘启动失败: {e}")
        traceback.print_exc()

    # ---- 全局快捷键 ----
    try:
        hotkey = HotkeyListener(on_show)
        hotkey.start()
        log("全局快捷键 Ctrl+Shift+V 已注册")
    except Exception as e:
        log(f"全局快捷键注册失败 (可能需要管理员权限): {e}")

    # ---- Webview 窗口 ----
    try:
        from src.webview_app import WebviewApp
        webview_app = WebviewApp(bridge, title="CopyThat", width=420, height=560)
        bridge._window = webview_app
        webview_app.create_window()
        log("Webview 窗口已创建")
    except Exception as e:
        log(f"Webview 窗口创建失败: {e}")
        traceback.print_exc()
        # 即使 webview 失败，托盘仍然可用
        log("托盘模式运行中（无面板功能）")
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        dm.stop_monitoring()
        tray.stop()
        hotkey.stop()
        log("CopyThat 已退出")
        return

    # ---- 启动 webview 事件循环（阻塞主线程） ----
    log("CopyThat 启动完成！点击托盘图标或按 Ctrl+Shift+V 打开面板")
    try:
        webview_app.start()
    except Exception as e:
        log(f"Webview 事件循环异常退出: {e}")
        traceback.print_exc()

    # ---- 清理 ----
    dm.stop_monitoring()
    tray.stop()
    hotkey.stop()
    log("CopyThat 已退出")


if __name__ == "__main__":
    main()
