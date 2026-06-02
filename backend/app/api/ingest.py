from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.alert import AlertRead
from app.schemas.common import ApiResponse
from app.schemas.log_event import LogEventRead, LogIngestRequest
from app.services.ingest import ingest_log


router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("", response_model=ApiResponse[dict], status_code=status.HTTP_201_CREATED)
def ingest_event(payload: LogIngestRequest, db: Session = Depends(get_db)) -> ApiResponse[dict]:
    try:
        event, alert = ingest_log(db, payload.source_name, payload.source_type, payload.raw_log)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Log ingest failed") from exc

    return ApiResponse(
        message="Log ingested successfully",
        data={
            "event": LogEventRead.model_validate(event),
            "alert": AlertRead.model_validate(alert) if alert else None,
        },
    )

