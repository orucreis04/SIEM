from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.log_event import LogEvent
from app.schemas.alert import AlertRead
from app.schemas.analytics import IpInvestigation
from app.schemas.common import ApiResponse
from app.schemas.log_event import LogEventRead


router = APIRouter(prefix="/api/investigation", tags=["investigation"])


@router.get("/ip/{ip_address}", response_model=ApiResponse[IpInvestigation])
def investigate_ip(ip_address: str, db: Session = Depends(get_db)) -> ApiResponse[IpInvestigation]:
    summary = (
        db.query(
            func.count(LogEvent.id).label("total_events"),
            func.max(LogEvent.risk_score).label("max_risk_score"),
            func.avg(LogEvent.risk_score).label("average_risk_score"),
            func.min(LogEvent.occurred_at).label("first_seen"),
            func.max(LogEvent.occurred_at).label("last_seen"),
        )
        .filter(LogEvent.src_ip == ip_address)
        .one()
    )

    if summary.total_events == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="IP address not found")

    event_type_rows = (
        db.query(LogEvent.event_type, func.count(LogEvent.id))
        .filter(LogEvent.src_ip == ip_address)
        .group_by(LogEvent.event_type)
        .all()
    )
    severity_rows = (
        db.query(LogEvent.severity, func.count(LogEvent.id))
        .filter(LogEvent.src_ip == ip_address)
        .group_by(LogEvent.severity)
        .all()
    )
    related_events = (
        db.query(LogEvent)
        .filter(LogEvent.src_ip == ip_address)
        .order_by(LogEvent.created_at.desc())
        .limit(50)
        .all()
    )
    related_alerts = (
        db.query(Alert)
        .join(LogEvent)
        .filter(LogEvent.src_ip == ip_address)
        .order_by(Alert.created_at.desc())
        .limit(20)
        .all()
    )

    data = IpInvestigation(
        ip_address=ip_address,
        total_events=summary.total_events,
        total_alerts=(
            db.query(Alert)
            .join(LogEvent)
            .filter(LogEvent.src_ip == ip_address)
            .count()
        ),
        open_alerts=(
            db.query(Alert)
            .join(LogEvent)
            .filter(LogEvent.src_ip == ip_address, Alert.status == "open")
            .count()
        ),
        max_risk_score=summary.max_risk_score or 0,
        average_risk_score=round(float(summary.average_risk_score or 0), 2),
        first_seen=summary.first_seen.isoformat(),
        last_seen=summary.last_seen.isoformat(),
        event_type_distribution={event_type: count for event_type, count in event_type_rows},
        severity_distribution={severity: count for severity, count in severity_rows},
        related_events=[LogEventRead.model_validate(event) for event in related_events],
        related_alerts=[AlertRead.model_validate(alert) for alert in related_alerts],
    )
    return ApiResponse(message="IP investigation generated", data=data)
