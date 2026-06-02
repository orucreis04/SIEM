from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LogIngestRequest(BaseModel):
    source_name: str = Field(default="default")
    source_type: str = Field(pattern="^(ssh|web|firewall)$")
    raw_log: str = Field(min_length=1)


class LogEventRead(BaseModel):
    id: int
    source_id: int | None
    event_type: str
    severity: str
    risk_score: int
    src_ip: str | None
    dst_ip: str | None
    username: str | None
    user_agent: str | None
    http_method: str | None
    url_path: str | None
    status_code: int | None
    action: str | None
    protocol: str | None
    raw_log: str
    normalized: dict
    occurred_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LogEventList(BaseModel):
    items: list[LogEventRead]
    total: int
    limit: int
    offset: int

