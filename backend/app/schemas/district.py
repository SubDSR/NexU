from __future__ import annotations
from app.schemas.common import BaseSchema


class DistrictContextResponse(BaseSchema):
    district: str
    reported_rate: int  # denuncias por 100 mil habitantes
    reported_count: int
    population: int
    population_year: int
    period_from: str
    period_to: str
    included_crimes: list[str]
    source: str
