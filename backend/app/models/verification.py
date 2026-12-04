from __future__ import annotations
from pydantic import BaseModel, ConfigDict


class Verification(BaseModel):
    """Solicitud de verificación de identidad (DNI) y propiedad de un propietario."""
    model_config = ConfigDict(frozen=False)

    id: int
    user_id: int
    property_id: int
    dni: str                      # dato sensible: nunca se expone fuera del panel de revisión
    evidence_url: str | None = None
    notes: str | None = None
    status: str                   # 'pending' | 'approved' | 'rejected'
    review_note: str | None = None
    created_at: str               # ISO datetime
    reviewed_at: str | None = None
