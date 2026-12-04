from __future__ import annotations
from typing import Literal
from pydantic import Field, field_validator
from app.schemas.common import BaseSchema


class CreateVerificationRequest(BaseSchema):
    dni: str = Field(pattern=r"^\d{8}$", description="DNI de 8 dígitos")
    property_id: int
    evidence_url: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("evidence_url")
    @classmethod
    def _http_only(cls, v: str | None) -> str | None:
        if v is not None and not v.lower().startswith(("http://", "https://")):
            raise ValueError("evidenceUrl debe ser un enlace http(s)")
        return v


class VerificationResponse(BaseSchema):
    """Vista del propietario: el DNI sale enmascarado."""
    id: int
    property_id: int
    property_title: str | None = None
    dni_masked: str
    evidence_url: str | None
    notes: str | None
    status: str
    review_note: str | None
    created_at: str
    reviewed_at: str | None


class AdminVerificationResponse(BaseSchema):
    """Vista del equipo de revisión: incluye el DNI completo para contrastarlo."""
    id: int
    user_id: int
    host_name: str
    host_email: str
    property_id: int
    property_title: str | None = None
    dni: str
    evidence_url: str | None
    notes: str | None
    status: str
    review_note: str | None
    created_at: str
    reviewed_at: str | None


class ReviewVerificationRequest(BaseSchema):
    decision: Literal["approved", "rejected"]
    note: str | None = Field(default=None, max_length=500)
