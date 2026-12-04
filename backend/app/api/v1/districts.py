from __future__ import annotations
from fastapi import APIRouter, HTTPException
from app.schemas.district import DistrictContextResponse
from app.services import district_context

router = APIRouter(prefix="/districts", tags=["districts"])


@router.get("/{name}/crime-context", response_model=DistrictContextResponse)
def crime_context(name: str) -> DistrictContextResponse:
    """Denuncias registradas en el distrito (informativo; no es un indicador de riesgo)."""
    data = district_context.obtener(name)
    if data is None:
        raise HTTPException(status_code=404, detail="Sin datos para este distrito")
    return DistrictContextResponse(**data)
