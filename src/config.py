"""
CopyThat 配置模块
定义所有路径常量和默认设置
"""
import os
import sys

# 数据存储根目录：项目目录下的 data/
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(_BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "copythat.db")
IMAGES_DIR = os.path.join(DATA_DIR, "images")

# 默认设置
DEFAULT_RETENTION_DAYS = 7      # 默认保留 7 天
DEFAULT_MAX_RECORDS = 500        # 默认最多 500 条
CLIPBOARD_POLL_INTERVAL = 500    # 剪贴板轮询间隔（毫秒）

# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)
