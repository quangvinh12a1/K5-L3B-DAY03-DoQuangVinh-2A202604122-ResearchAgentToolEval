from __future__ import annotations

from datetime import datetime, timezone as dt_timezone
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
WEEKDAYS_VI = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]


def _utcnow() -> datetime:
    """Separate function so tests can freeze time with monkeypatch."""
    return datetime.now(dt_timezone.utc)


def get_current_time(timezone: str = DEFAULT_TIMEZONE) -> dict[str, Any]:
    """Return the current date/time in an IANA timezone. Never raises: errors come back as a dict."""
    if timezone is None or (isinstance(timezone, str) and not timezone.strip()):
        timezone = DEFAULT_TIMEZONE
    if not isinstance(timezone, str):
        return {"tool": "current_time", "error": "invalid_timezone",
                "message": f"timezone must be a string, got {type(timezone).__name__}"}
    tz_name = timezone.strip()
    try:
        tz = ZoneInfo(tz_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        return {"tool": "current_time", "error": "unknown_timezone",
                "message": f"Unknown IANA timezone '{tz_name}' ({type(exc).__name__}). "
                           "Use names like 'Asia/Ho_Chi_Minh' or 'UTC'."}
    now = _utcnow().astimezone(tz)
    offset = now.strftime("%z")
    return {
        "tool": "current_time",
        "timezone": tz_name,
        "iso": now.isoformat(timespec="seconds"),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": WEEKDAYS_VI[now.weekday()],
        "utc_offset": f"{offset[:3]}:{offset[3:]}",
    }
