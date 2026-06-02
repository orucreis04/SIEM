import re
from datetime import UTC, datetime

from app.parsers.base import base_event


KEY_VALUE_RE = re.compile(r"(?P<key>[A-Z_]+)=(?P<value>[^\s]+)")


def parse_firewall_log(raw_log: str) -> dict:
    event = base_event(raw_log, "firewall")
    event["occurred_at"] = datetime.now(UTC)
    fields = {match.group("key").lower(): match.group("value") for match in KEY_VALUE_RE.finditer(raw_log)}

    action = fields.get("action") or fields.get("act")
    src_ip = fields.get("src") or fields.get("src_ip")
    dst_ip = fields.get("dst") or fields.get("dst_ip")
    protocol = fields.get("proto") or fields.get("protocol")

    if not fields:
        event["event_type"] = "firewall_unknown"
        event["normalized"] = {"category": "network", "parser": "firewall", "parse_status": "partial"}
        return event

    event_type = "firewall_traffic"
    if action and action.upper() in {"DROP", "DENY", "BLOCK"}:
        event_type = "firewall_block"

    event.update(
        {
            "event_type": event_type,
            "severity": "medium" if event_type == "firewall_block" else "low",
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "action": action.lower() if action else None,
            "protocol": protocol.lower() if protocol else None,
            "normalized": {"category": "network", "parser": "firewall", "fields": fields},
        }
    )
    return event

