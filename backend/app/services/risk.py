from collections.abc import Mapping


def calculate_risk_score(event: Mapping) -> int:
    score = 10
    event_type = event.get("event_type")
    status_code = event.get("status_code")
    action = (event.get("action") or "").lower()
    url_path = (event.get("url_path") or "").lower()

    if event_type in {"ssh_failed_login", "ssh_invalid_user"}:
        score += 60
    if event_type == "ssh_success_login":
        score += 5
    if event_type == "web_suspicious_request":
        score += 55
    if isinstance(status_code, int) and status_code >= 500:
        score += 25
    if action in {"drop", "deny", "block"}:
        score += 60
    if any(fragment in url_path for fragment in ("../", "%2e%2e", "union", "select", "/etc/passwd", ".env")):
        score += 25
    if not event.get("src_ip"):
        score -= 5

    return max(0, min(score, 100))


def severity_from_score(score: int) -> str:
    if score >= 85:
        return "critical"
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"
