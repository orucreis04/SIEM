from sqlalchemy.orm import Session

from app.models.log_event import LogEvent
from app.models.source import Source
from app.parsers import parse_firewall_log, parse_ssh_auth_log, parse_web_access_log
from app.services.alerts import create_alert_if_needed
from app.services.risk import calculate_risk_score, severity_from_score


PARSERS = {
    "ssh": parse_ssh_auth_log,
    "web": parse_web_access_log,
    "firewall": parse_firewall_log,
}


def get_or_create_source(db: Session, name: str, source_type: str) -> Source:
    source = db.query(Source).filter(Source.name == name).first()
    if source:
        return source

    source = Source(name=name, source_type=source_type)
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


def ingest_log(db: Session, source_name: str, source_type: str, raw_log: str) -> tuple[LogEvent, object | None]:
    parser = PARSERS.get(source_type)
    if parser is None:
        raise ValueError(f"Unsupported source_type: {source_type}")

    source = get_or_create_source(db, source_name, source_type)
    normalized = parser(raw_log)
    risk_score = calculate_risk_score(normalized)
    severity = severity_from_score(risk_score)

    event = LogEvent(
        source_id=source.id,
        event_type=normalized["event_type"],
        severity=severity,
        risk_score=risk_score,
        src_ip=normalized.get("src_ip"),
        dst_ip=normalized.get("dst_ip"),
        username=normalized.get("username"),
        user_agent=normalized.get("user_agent"),
        http_method=normalized.get("http_method"),
        url_path=normalized.get("url_path"),
        status_code=normalized.get("status_code"),
        action=normalized.get("action"),
        protocol=normalized.get("protocol"),
        raw_log=raw_log,
        normalized=normalized.get("normalized", {}),
        occurred_at=normalized["occurred_at"],
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    alert = create_alert_if_needed(db, event)
    return event, alert

