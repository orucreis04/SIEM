import re
from datetime import UTC, datetime

from app.parsers.base import base_event


ACCESS_LOG_RE = re.compile(
    r'(?P<src_ip>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+[^"]+"\s+'
    r"(?P<status>\d{3})\s+(?P<size>\S+)"
    r'(?:\s+"(?P<referer>[^"]*)"\s+"(?P<user_agent>[^"]*)")?'
)


def parse_web_access_log(raw_log: str) -> dict:
    event = base_event(raw_log, "web")
    event["occurred_at"] = datetime.now(UTC)

    match = ACCESS_LOG_RE.search(raw_log)
    if not match:
        event["event_type"] = "web_access_unknown"
        event["normalized"] = {"category": "web", "parser": "web_access", "parse_status": "partial"}
        return event

    status_code = int(match.group("status"))
    method = match.group("method")
    path = match.group("path")
    event_type = "web_access"

    suspicious_fragments = ("../", "%2e%2e", "union", "select", "/etc/passwd", "wp-admin", ".env")
    if status_code >= 500:
        event_type = "web_server_error"
    elif any(fragment in path.lower() for fragment in suspicious_fragments):
        event_type = "web_suspicious_request"

    event.update(
        {
            "src_ip": match.group("src_ip"),
            "event_type": event_type,
            "severity": "medium" if event_type != "web_access" else "low",
            "http_method": method,
            "url_path": path,
            "status_code": status_code,
            "user_agent": match.group("user_agent"),
            "action": "http_request",
            "normalized": {
                "category": "web",
                "method": method,
                "path": path,
                "status_code": status_code,
                "parser": "web_access",
            },
        }
    )
    return event

