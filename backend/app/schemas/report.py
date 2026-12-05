from __future__ import annotations
from pydantic import Field
from app.schemas.common import BaseSchema


class CreateReportRequest(BaseSchema):
    reason: str = Field(min_length=3, max_length=120)
    details: str | None = Field(default=None, max_length=500)


class ReportResponse(BaseSchema):
    id: int
    property_id: int
    reporter_id: int
    reason: str
    details: str | None
    status: str
    created_at: str
