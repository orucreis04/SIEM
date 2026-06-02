from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.log_event import LogEvent


def analyze_ip(db: Session, ip: str) -> dict:
    events = db.query(LogEvent).filter(LogEvent.src_ip == ip).all()
    if not events:
        return {
            "ip": ip,
            "event_count": 0,
            "alert_count": 0,
            "max_risk_score": 0,
            "avg_risk_score": 0,
            "event_types": {},
        }

    event_ids = [event.id for event in events]
    event_types: dict[str, int] = {}
    for event in events:
        event_types[event.event_type] = event_types.get(event.event_type, 0) + 1

    return {
        "ip": ip,
        "event_count": len(events),
        "alert_count": db.query(Alert).filter(Alert.event_id.in_(event_ids)).count(),
        "max_risk_score": max(event.risk_score for event in events),
        "avg_risk_score": round(sum(event.risk_score for event in events) / len(events), 2),
        "event_types": event_types,
    }


def dashboard_summary(db: Session) -> dict:
    top_source_ips = (
        db.query(LogEvent.src_ip, func.count(LogEvent.id).label("count"), func.max(LogEvent.risk_score).label("max_risk"))
        .filter(LogEvent.src_ip.isnot(None))
        .group_by(LogEvent.src_ip)
        .order_by(func.count(LogEvent.id).desc())
        .limit(5)
        .all()
    )
    event_type_rows = db.query(LogEvent.event_type, func.count(LogEvent.id)).group_by(LogEvent.event_type).all()
    recent_alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(5).all()
    recent_events = db.query(LogEvent).order_by(LogEvent.created_at.desc()).limit(8).all()

    return {
        "total_events": db.query(LogEvent).count(),
        "total_alerts": db.query(Alert).count(),
        "open_alerts": db.query(Alert).filter(Alert.status == "open").count(),
        "high_risk_events": db.query(LogEvent).filter(LogEvent.risk_score >= 70).count(),
        "top_source_ips": [{"ip": row.src_ip, "count": row.count, "max_risk": row.max_risk} for row in top_source_ips],
        "recent_alerts": [
            {
                "id": alert.id,
                "title": alert.title,
                "severity": alert.severity,
                "status": alert.status,
                "risk_score": alert.risk_score,
                "created_at": alert.created_at.isoformat(),
            }
            for alert in recent_alerts
        ],
        "recent_events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "severity": event.severity,
                "src_ip": event.src_ip,
                "risk_score": event.risk_score,
                "created_at": event.created_at.isoformat(),
            }
            for event in recent_events
        ],
        "events_by_type": {event_type: count for event_type, count in event_type_rows},
    }
