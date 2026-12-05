from __future__ import annotations
from app.models.report import PropertyReport


class MemoryReportRepository:
    def __init__(self) -> None:
        self._store: dict[int, PropertyReport] = {}

    def next_id(self) -> int:
        return max(self._store.keys(), default=0) + 1

    def create(self, report: PropertyReport) -> PropertyReport:
        self._store[report.id] = report
        return report

    def get_all(self) -> list[PropertyReport]:
        return sorted(self._store.values(), key=lambda r: (r.created_at, r.id))

    def get_by_property_id(self, property_id: int) -> list[PropertyReport]:
        return [r for r in self._store.values() if r.property_id == property_id]

    def has_reported(self, property_id: int, user_id: int) -> bool:
        return any(r.property_id == property_id and r.reporter_id == user_id for r in self._store.values())
