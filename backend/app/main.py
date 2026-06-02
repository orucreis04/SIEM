from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.api import alerts, analytics, dashboard, events, ingest, investigation
from app.config import get_settings
from app.database import Base, engine, get_db
from app import models  # noqa: F401
from app.schemas.common import ApiResponse
from app.utils.health import database_is_ready


settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health", response_model=ApiResponse[dict])
def health(db: Session = Depends(get_db)) -> ApiResponse[dict]:
    database_is_ready(db)
    return ApiResponse(message="Service is healthy", data={"database": "ready"})


app.include_router(dashboard.router)
app.include_router(ingest.router)
app.include_router(events.router)
app.include_router(alerts.router)
app.include_router(analytics.router)
app.include_router(investigation.router)
