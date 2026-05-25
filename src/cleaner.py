"""
CopyThat 自动清理模块
按天数和条数自动清理过期记录（置顶记录不受影响）
"""
import os
from src import database as db


def cleanup_by_days(retention_days):
    """清理超过保留天数的非置顶记录，返回删除数量"""
    records = db.get_expired_records(retention_days)
    for r in records:
        if r.get("image_path") and os.path.exists(r["image_path"]):
            os.remove(r["image_path"])
        db.delete_records_batch([r["id"]])
    return len(records)


def cleanup_by_count(max_records):
    """保留最近 max_records 条非置顶记录，超出部分删除，返回删除数量"""
    # 先统计非置顶总数
    conn = db.get_connection()
    unpinned_count = conn.execute(
        "SELECT COUNT(*) as cnt FROM records WHERE pinned = 0"
    ).fetchone()["cnt"]
    conn.close()

    if unpinned_count <= max_records:
        return 0

    # 超出部分 = 总数 - 上限
    excess = unpinned_count - max_records
    records = db.get_excess_records(excess)
    for r in records:
        if r.get("image_path") and os.path.exists(r["image_path"]):
            os.remove(r["image_path"])
        db.delete_records_batch([r["id"]])
    return len(records)


def run_cleanup():
    """执行完整的自动清理流程"""
    retention_days = int(db.get_setting("retention_days", 7))
    max_records = int(db.get_setting("max_records", 500))

    cleaned_days = cleanup_by_days(retention_days)
    cleaned_count = cleanup_by_count(max_records)

    if cleaned_days > 0 or cleaned_count > 0:
        print(f"[清理] 按天数清理 {cleaned_days} 条，按条数清理 {cleaned_count} 条")
