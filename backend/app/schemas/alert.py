from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


ALLOWED_ALERT_STATUSES = {"open", "investigating", "closed", "false_positive"}


class AlertRead(BaseModel):
    id: int
    event_id: int
    title: str
    description: str
    severity: str
    status: str
    risk_score: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertList(BaseModel):
    items: list[AlertRead]
    total: int
    limit: int


class AlertStatusUpdate(BaseModel):
    status: str = Field(min_length=1)


class AlertStatsSummary(BaseModel):
    total_alerts: int
    open_alerts: int
    investigating_alerts: int
    closed_alerts: int
    false_positive_alerts: int
    critical_alerts: int
    high_alerts: int
