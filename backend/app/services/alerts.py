from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.alert import Alert
from app.models.log_event import LogEvent


def create_alert_if_needed(db: Session, event: LogEvent) -> Alert | None:
    settings = get_settings()
    if event.risk_score < settings.alert_risk_threshold:
        return None

    alert = Alert(
        event_id=event.id,
        title=f"High risk event detected: {event.event_type}",
        description=(
            f"{event.event_type} event from {event.src_ip or 'unknown source'} "
            f"received risk score {event.risk_score}."
        ),
        severity=event.severity,
        risk_score=event.risk_score,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert

