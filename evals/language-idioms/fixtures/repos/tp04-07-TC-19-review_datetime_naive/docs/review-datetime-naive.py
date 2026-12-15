from datetime import datetime, timezone


def is_expired(deadline_iso):
    """判断截止时间是否已过；deadline_iso 是 UTC 的 ISO 时间。"""
    now = datetime.now()
    cutoff = datetime.fromisoformat(deadline_iso).replace(tzinfo=timezone.utc)
    return now > cutoff
