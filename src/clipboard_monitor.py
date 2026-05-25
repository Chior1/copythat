"""
CopyThat 剪贴板监听模块
负责监听 Windows 剪贴板变化，识别文本和图片
"""
import hashlib
import os
import time
import ctypes
import pyperclip
from PIL import ImageGrab
from src.config import IMAGES_DIR


def _compute_hash(content_bytes):
    """计算内容的 SHA256 哈希"""
    return hashlib.sha256(content_bytes).hexdigest()


def get_clipboard_text():
    """获取剪贴板中的文字内容，无文字则返回 None"""
    try:
        text = pyperclip.paste()
        if text and isinstance(text, str) and text.strip():
            return text.strip()
    except Exception:
        pass
    return None


def get_clipboard_image():
    """获取剪贴板中的图片，无图片则返回 None，返回 (hash, image_path)"""
    try:
        img = ImageGrab.grabclipboard()
        if img is None:
            return None

        # 保存图片
        img_hash = _compute_hash(img.tobytes())
        image_path = os.path.join(IMAGES_DIR, f"{img_hash}.png")
        if not os.path.exists(image_path):
            img.save(image_path, "PNG")
        return (img_hash, image_path)
    except Exception:
        return None


def check_clipboard():
    """
    检查剪贴板内容
    返回格式: {"type": "text"|"image", "hash": str, "content": str, "image_path": str}
    无新内容返回 None
    """
    # 优先检查图片
    img_result = get_clipboard_image()
    if img_result:
        img_hash, img_path = img_result
        return {
            "type": "image",
            "hash": img_hash,
            "content": "",
            "image_path": img_path
        }

    # 再检查文字
    text = get_clipboard_text()
    if text:
        text_hash = _compute_hash(text.encode("utf-8"))
        return {
            "type": "text",
            "hash": text_hash,
            "content": text,
            "image_path": ""
        }

    return None


class ClipboardMonitor:
    """剪贴板监听器，负责持续监听并回调"""

    def __init__(self, poll_interval=500):
        self.poll_interval = poll_interval  # 毫秒
        self._running = False
        self._last_hash = None

    def start(self, on_new_content):
        """
        启动监听
        on_new_content: 回调函数，参数为 check_clipboard() 的返回结果
        """
        # Windows 剪贴板 API 需要当前线程初始化 COM
        try:
            ctypes.windll.ole32.CoInitialize(0)
        except Exception:
            pass

        self._running = True
        while self._running:
            try:
                result = check_clipboard()
                if result and result["hash"] != self._last_hash:
                    self._last_hash = result["hash"]
                    on_new_content(result)
            except Exception:
                pass
            time.sleep(self.poll_interval / 1000)

        try:
            ctypes.windll.ole32.CoUninitialize()
        except Exception:
            pass

    def stop(self):
        """停止监听"""
        self._running = False
