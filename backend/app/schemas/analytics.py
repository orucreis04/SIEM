from pydantic import BaseModel

from app.schemas.alert import AlertRead
from app.schemas.log_event import LogEventRead


class IpAnalysis(BaseModel):
    ip: str
    event_count: int
    alert_count: int
    max_risk_score: int
    avg_risk_score: float
    event_types: dict[str, int]


class DashboardSummary(BaseModel):
    total_events: int
    total_alerts: int
    open_alerts: int
    high_risk_events: int
    top_source_ips: list[dict]
    recent_alerts: list[dict]
    recent_events: list[dict]
    events_by_type: dict[str, int]


class IpInvestigation(BaseModel):
    ip_address: str
    total_events: int
    total_alerts: int
    open_alerts: int
    max_risk_score: int
    average_risk_score: float
    first_seen: str
    last_seen: str
    event_type_distribution: dict[str, int]
    severity_distribution: dict[str, int]
    related_events: list[LogEventRead]
    related_alerts: list[AlertRead]
