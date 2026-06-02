from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SourceCreate(BaseModel):
    name: str
    source_type: str
    description: str | None = None


class SourceRead(SourceCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

