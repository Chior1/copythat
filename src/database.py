"""
CopyThat 数据库模块
管理 SQLite 数据库的创建、查询、写入操作
"""
import sqlite3
import os
import uuid
from datetime import datetime
from src.config import DB_PATH


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库表结构"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS records (
            id TEXT PRIMARY KEY,
            type TEXT NOT NULL CHECK(type IN ('text', 'image')),
            content TEXT DEFAULT '',
            image_path TEXT DEFAULT '',
            content_hash TEXT NOT NULL,
            pinned INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_records_created_at
            ON records(created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_records_pinned
            ON records(pinned);
        CREATE INDEX IF NOT EXISTS idx_records_hash
            ON records(content_hash);

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    ''')
    conn.commit()
    conn.close()


def get_setting(key, default=None):
    """获取设置项"""
    conn = get_connection()
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    conn.close()
    if row:
        return row["value"]
    return default


def set_setting(key, value):
    """写入或更新设置项"""
    conn = get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
        (key, str(value))
    )
    conn.commit()
    conn.close()


def add_record(record_type, content, content_hash, image_path=""):
    """添加一条复制记录"""
    conn = get_connection()
    record_id = uuid.uuid4().hex
    now = datetime.now().isoformat()
    conn.execute(
        "INSERT INTO records (id, type, content, image_path, content_hash, pinned, created_at) "
        "VALUES (?, ?, ?, ?, ?, 0, ?)",
        (record_id, record_type, content, image_path, content_hash, now)
    )
    conn.commit()
    conn.close()
    return record_id


def get_last_record_hash():
    """获取最新记录的内容哈希，用于去重"""
    conn = get_connection()
    row = conn.execute(
        "SELECT content_hash FROM records ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    if row:
        return row["content_hash"]
    return None


def get_records(search="", limit=200, offset=0):
    """获取记录列表，支持搜索，置顶优先然后按时间倒序"""
    conn = get_connection()
    if search:
        sql = '''
            SELECT * FROM records
            WHERE type = 'text' AND content LIKE ?
            ORDER BY pinned DESC, created_at DESC
            LIMIT ? OFFSET ?
        '''
        params = (f"%{search}%", limit, offset)
    else:
        sql = '''
            SELECT * FROM records
            ORDER BY pinned DESC, created_at DESC
            LIMIT ? OFFSET ?
        '''
        params = (limit, offset)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_record(record_id):
    """删除一条记录，如果是图片则同时删除图片文件"""
    conn = get_connection()
    row = conn.execute("SELECT image_path FROM records WHERE id = ?", (record_id,)).fetchone()
    if row and row["image_path"] and os.path.exists(row["image_path"]):
        os.remove(row["image_path"])
    conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()


def toggle_pin(record_id):
    """切换置顶状态，返回新状态"""
    conn = get_connection()
    row = conn.execute("SELECT pinned FROM records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        return None
    new_pinned = 0 if row["pinned"] else 1
    conn.execute("UPDATE records SET pinned = ? WHERE id = ?", (new_pinned, record_id))
    conn.commit()
    conn.close()
    return new_pinned


def get_record_count():
    """获取总记录数"""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) as cnt FROM records").fetchone()["cnt"]
    conn.close()
    return count


def get_expired_records(retention_days):
    """获取超过保留天数的非置顶记录"""
    conn = get_connection()
    rows = conn.execute('''
        SELECT id, image_path FROM records
        WHERE pinned = 0
          AND created_at < datetime('now', ?)
        ORDER BY created_at ASC
    ''', (f"-{retention_days} days",)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_excess_records(max_records):
    """获取超出条数限制的最旧非置顶记录"""
    conn = get_connection()
    rows = conn.execute('''
        SELECT id, image_path FROM records
        WHERE pinned = 0
        ORDER BY created_at ASC
        LIMIT ?
    ''', (max_records,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_records_batch(record_ids):
    """批量删除记录"""
    conn = get_connection()
    for rid in record_ids:
        conn.execute("DELETE FROM records WHERE id = ?", (rid,))
    conn.commit()
    conn.close()


def get_record_by_id(record_id):
    """获取单条记录"""
    conn = get_connection()
    row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    if row:
        return dict(row)
    return None
