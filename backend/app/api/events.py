from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.log_event import LogEvent
from app.models.source import Source
from app.schemas.common import ApiResponse
from app.schemas.log_event import LogEventList, LogEventRead


router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=ApiResponse[LogEventList])
def list_events(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    source_type: str | None = Query(default=None),
    src_ip: str | None = Query(default=None),
    event_type: str | None = Query(default=None),
) -> ApiResponse[LogEventList]:
    query = db.query(LogEvent)
    if source_type:
        query = query.join(Source).filter(Source.source_type == source_type)
    if src_ip:
        query = query.filter(LogEvent.src_ip == src_ip)
    if event_type:
        query = query.filter(LogEvent.event_type == event_type)

    total = query.count()
    events = query.order_by(LogEvent.created_at.desc()).offset(offset).limit(limit).all()
    return ApiResponse(
        message="Events listed successfully",
        data=LogEventList(
            items=[LogEventRead.model_validate(event) for event in events],
            total=total,
            limit=limit,
            offset=offset,
        ),
    )
