from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.log_event import LogEvent
from app.schemas.alert import (
    ALLOWED_ALERT_STATUSES,
    AlertList,
    AlertRead,
    AlertStatsSummary,
    AlertStatusUpdate,
)
from app.schemas.common import ApiResponse


router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("/stats/summary", response_model=ApiResponse[AlertStatsSummary])
def alert_stats_summary(db: Session = Depends(get_db)) -> ApiResponse[AlertStatsSummary]:
    data = AlertStatsSummary(
        total_alerts=db.query(Alert).count(),
        open_alerts=db.query(Alert).filter(Alert.status == "open").count(),
        investigating_alerts=db.query(Alert).filter(Alert.status == "investigating").count(),
        closed_alerts=db.query(Alert).filter(Alert.status == "closed").count(),
        false_positive_alerts=db.query(Alert).filter(Alert.status == "false_positive").count(),
        critical_alerts=db.query(Alert).filter(Alert.severity == "critical").count(),
        high_alerts=db.query(Alert).filter(Alert.severity == "high").count(),
    )
    return ApiResponse(message="Alert statistics generated", data=data)


@router.get("", response_model=ApiResponse[AlertList])
def list_alerts(
    db: Session = Depends(get_db),
    severity: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    source_ip: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
) -> ApiResponse[AlertList]:
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity)
    if status_filter:
        query = query.filter(Alert.status == status_filter)
    if source_ip:
        query = query.join(LogEvent).filter(LogEvent.src_ip == source_ip)

    total = query.count()
    alerts = query.order_by(Alert.created_at.desc()).limit(limit).all()
    return ApiResponse(
        message="Alerts listed successfully",
        data=AlertList(items=[AlertRead.model_validate(alert) for alert in alerts], total=total, limit=limit),
    )


@router.get("/{alert_id}", response_model=ApiResponse[AlertRead])
def get_alert(alert_id: int, db: Session = Depends(get_db)) -> ApiResponse[AlertRead]:
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    return ApiResponse(message="Alert retrieved successfully", data=AlertRead.model_validate(alert))


@router.patch("/{alert_id}/status", response_model=ApiResponse[AlertRead])
def update_alert_status(
    alert_id: int,
    payload: AlertStatusUpdate,
    db: Session = Depends(get_db),
) -> ApiResponse[AlertRead]:
    if payload.status not in ALLOWED_ALERT_STATUSES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid alert status")

    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    alert.status = payload.status
    db.commit()
    db.refresh(alert)
    return ApiResponse(message="Alert status updated successfully", data=AlertRead.model_validate(alert))
