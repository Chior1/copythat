"""
CopyThat 数据管理模块
整合剪贴板监听和数据库操作，提供统一的数据层接口
"""
from src import database as db
from src.clipboard_monitor import ClipboardMonitor
from src.cleaner import run_cleanup


class DataManager:
    """数据管理器，封装所有数据操作"""

    def __init__(self, poll_interval=500):
        db.init_db()
        self.monitor = ClipboardMonitor(poll_interval=poll_interval)
        self._init_default_settings()

    def _init_default_settings(self):
        """初始化默认设置（仅在首次运行时）"""
        from src.config import DEFAULT_RETENTION_DAYS, DEFAULT_MAX_RECORDS
        if db.get_setting("retention_days") is None:
            db.set_setting("retention_days", DEFAULT_RETENTION_DAYS)
        if db.get_setting("max_records") is None:
            db.set_setting("max_records", DEFAULT_MAX_RECORDS)

    def handle_new_clipboard(self, clip_data):
        """处理新剪贴板内容"""
        last_hash = db.get_last_record_hash()
        if clip_data["hash"] == last_hash:
            return  # 去重：和上一条内容相同，跳过

        db.add_record(
            record_type=clip_data["type"],
            content=clip_data["content"],
            content_hash=clip_data["hash"],
            image_path=clip_data.get("image_path", "")
        )
        run_cleanup()

    def start_monitoring(self):
        """启动剪贴板监听"""
        self.monitor.start(self.handle_new_clipboard)

    def stop_monitoring(self):
        """停止剪贴板监听"""
        self.monitor.stop()

    # ---- 以下为 UI 层调用的数据接口 ----

    def get_records(self, search="", limit=200, offset=0):
        """获取记录列表"""
        return db.get_records(search=search, limit=limit, offset=offset)

    def get_record_by_id(self, record_id):
        """获取单条记录"""
        return db.get_record_by_id(record_id)

    def delete_record(self, record_id):
        """删除记录"""
        db.delete_record(record_id)

    def toggle_pin(self, record_id):
        """切换置顶"""
        return db.toggle_pin(record_id)

    def get_setting(self, key, default=None):
        """获取设置"""
        return db.get_setting(key, default)

    def set_setting(self, key, value):
        """更新设置"""
        db.set_setting(key, value)

    def get_record_count(self):
        """获取总记录数"""
        return db.get_record_count()
