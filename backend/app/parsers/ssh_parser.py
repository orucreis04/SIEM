import re
from datetime import UTC, datetime

from app.parsers.base import base_event


SSH_PATTERNS = [
    (
        "ssh_failed_login",
        re.compile(r"Failed password for (?:invalid user )?(?P<username>\S+) from (?P<src_ip>\S+)"),
    ),
    (
        "ssh_success_login",
        re.compile(r"Accepted \S+ for (?P<username>\S+) from (?P<src_ip>\S+)"),
    ),
    (
        "ssh_invalid_user",
        re.compile(r"Invalid user (?P<username>\S+) from (?P<src_ip>\S+)"),
    ),
]


def parse_ssh_auth_log(raw_log: str) -> dict:
    event = base_event(raw_log, "ssh")
    event["occurred_at"] = datetime.now(UTC)

    for event_type, pattern in SSH_PATTERNS:
        match = pattern.search(raw_log)
        if not match:
            continue

        event.update(match.groupdict())
        event["event_type"] = event_type
        event["action"] = "login"
        event["severity"] = "medium" if event_type != "ssh_success_login" else "low"
        event["normalized"] = {
            "category": "authentication",
            "outcome": "success" if event_type == "ssh_success_login" else "failure",
            "parser": "ssh_auth",
        }
        return event

    event["normalized"] = {"category": "authentication", "parser": "ssh_auth", "parse_status": "partial"}
    return event

