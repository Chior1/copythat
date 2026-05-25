"""
CopyThat Webview 窗口模块
管理 pywebview 桌面窗口，通过内置 HTTP API 与前端通信
"""
import os
import sys
import json
import socket
import mimetypes
import threading
import webview
from http.server import HTTPServer, SimpleHTTPRequestHandler
from src.config import IMAGES_DIR


def _find_free_port():
    """找一个可用端口"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def _get_ui_dir():
    """获取 UI 文件所在目录"""
    if getattr(sys, "frozen", False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    for subdir in ["src/ui", "ui"]:
        ui_dir = os.path.join(base_dir, subdir)
        if os.path.isdir(ui_dir):
            return ui_dir
    return os.path.join(base_dir, "src", "ui")


def _make_api_handler(bridge):
    """创建集成 API 的 HTTP 请求处理器"""

    class APIHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=_get_ui_dir(), **kwargs)

        def log_message(self, format, *args):
            pass  # 静默 HTTP 日志

        def _send_json(self, data, status=200):
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", len(body))
            self.end_headers()
            self.wfile.write(body)

        def _read_body(self):
            length = int(self.headers.get("Content-Length", 0))
            if length > 0:
                return json.loads(self.rfile.read(length))
            return {}

        def do_GET(self):
            path = self.path.split("?")[0]

            if path == "/api/records":
                search = self._get_query_param("search", "")
                records = bridge.get_records(search=search)
                self._send_json(records)
                return

            if path == "/api/settings":
                settings = bridge.get_settings()
                self._send_json(settings)
                return

            if path == "/api/status":
                self._send_json({"ok": True})
                return

            # 图片服务：/images/xxx.png → 从本地图片目录读取
            if path.startswith("/images/"):
                filename = os.path.basename(path)
                image_path = os.path.join(IMAGES_DIR, filename)
                if os.path.isfile(image_path):
                    mime, _ = mimetypes.guess_type(image_path)
                    with open(image_path, "rb") as f:
                        data = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", mime or "image/png")
                    self.send_header("Content-Length", len(data))
                    self.end_headers()
                    self.wfile.write(data)
                else:
                    self._send_json({"error": "image not found"}, 404)
                return

            # 静态文件
            super().do_GET()

        def do_POST(self):
            if self.path == "/api/pin":
                body = self._read_body()
                record_id = body.get("id", "")
                new_state = bridge.toggle_pin(record_id)
                self._send_json({"pinned": new_state})
                return

            if self.path == "/api/delete":
                body = self._read_body()
                record_id = body.get("id", "")
                bridge.delete_record(record_id)
                self._send_json({"ok": True})
                return

            if self.path == "/api/settings":
                body = self._read_body()
                bridge.update_settings(body)
                self._send_json({"ok": True})
                return

            if self.path == "/api/paste":
                body = self._read_body()
                text = body.get("text", "")
                bridge.paste_to_clipboard(text)
                self._send_json({"ok": True})
                return

            if self.path == "/api/hide":
                if bridge._window:
                    bridge._window.hide()
                self._send_json({"ok": True})
                return

            self._send_json({"error": "not found"}, 404)

        def _get_query_param(self, name, default=""):
            import urllib.parse
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            return params.get(name, [default])[0]

    return APIHandler


class WebviewApp:
    """桌面窗口管理器"""

    def __init__(self, bridge, title="CopyThat", width=420, height=560):
        self._bridge = bridge
        self._title = title
        self._width = width
        self._height = height
        self._window = None
        self._server = None
        self._port = None

    def create_window(self):
        """创建窗口"""
        self._port = _find_free_port()

        # 创建带 API 的 HTTP 服务器
        api_handler = _make_api_handler(self._bridge)
        self._server = HTTPServer(("127.0.0.1", self._port), api_handler)
        server_thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        server_thread.start()

        url = f"http://127.0.0.1:{self._port}/index.html"

        self._window = webview.create_window(
            title=self._title,
            url=url,
            width=self._width,
            height=self._height,
            min_size=(320, 400),
            frameless=False,
            on_top=False,
            resizable=True,
            easy_drag=False,
        )
        self._bridge._window = self

    def show(self):
        if self._window:
            self._window.show()

    def hide(self):
        if self._window:
            self._window.hide()

    def toggle(self):
        if self._window:
            try:
                if hasattr(self._window, "visible") and self._window.visible:
                    self._window.hide()
                else:
                    self._window.show()
            except Exception:
                pass

    def start(self):
        webview.start(gui="edgechromium", debug=False)
        if self._server:
            self._server.shutdown()
