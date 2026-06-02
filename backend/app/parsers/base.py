from datetime import UTC, datetime
from typing import Any


def base_event(raw_log: str, source_type: str) -> dict[str, Any]:
    now = datetime.now(UTC)
    return {
        "source_type": source_type,
        "event_type": "unknown",
        "severity": "low",
        "risk_score": 0,
        "src_ip": None,
        "dst_ip": None,
        "username": None,
        "user_agent": None,
        "http_method": None,
        "url_path": None,
        "status_code": None,
        "action": None,
        "protocol": None,
        "raw_log": raw_log,
        "occurred_at": now,
        "normalized": {},
    }

