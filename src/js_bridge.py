"""
CopyThat JS Bridge 模块
暴露给前端 JavaScript 的 API 接口，通过 pywebview 的 js_api 机制通信
"""
import pyperclip


class Bridge:
    """前端 JS 可调用的 API 类，通过 window.pywebview.api.xxx() 访问"""

    def __init__(self, data_manager, window_controller=None):
        self._dm = data_manager
        self._window = window_controller

    def get_records(self, search="", limit=200, offset=0):
        """获取记录列表"""
        records = self._dm.get_records(search=search, limit=limit, offset=offset)
        return records

    def delete_record(self, record_id):
        """删除指定记录"""
        self._dm.delete_record(record_id)

    def toggle_pin(self, record_id):
        """切换置顶状态，返回新状态 (0 或 1)"""
        return self._dm.toggle_pin(record_id)

    def get_settings(self):
        """获取当前设置"""
        return {
            "retentionDays": int(self._dm.get_setting("retention_days", 7)),
            "maxRecords": int(self._dm.get_setting("max_records", 500)),
        }

    def update_settings(self, settings):
        """更新设置"""
        self._dm.set_setting("retention_days", settings.get("retentionDays", 7))
        self._dm.set_setting("max_records", settings.get("maxRecords", 500))

    def paste_to_clipboard(self, text):
        """将文字重新写入剪贴板"""
        try:
            pyperclip.copy(text)
        except Exception:
            pass

    def hide_window(self):
        """隐藏面板窗口"""
        if self._window:
            self._window.hide()
