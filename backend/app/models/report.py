from __future__ import annotations
from pydantic import BaseModel, ConfigDict


class PropertyReport(BaseModel):
    """Reporte de un anuncio realizado por un usuario."""
    model_config = ConfigDict(frozen=True)

    id: int
    property_id: int
    reporter_id: int
    reason: str
    details: str | None = None
    status: str  # 'open'
    created_at: str  # ISO datetime
