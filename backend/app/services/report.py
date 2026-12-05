from __future__ import annotations
from datetime import datetime
from app.core.exceptions import bad_request, conflict, not_found
from app.models.report import PropertyReport
from app.repositories.base import PropertyRepository, ReportRepository
from app.schemas.report import CreateReportRequest, ReportResponse


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


class ReportService:
    def __init__(self, repo: ReportRepository, props: PropertyRepository) -> None:
        self._repo = repo
        self._props = props

    def _to_response(self, report: PropertyReport) -> ReportResponse:
        return ReportResponse(
            id=report.id,
            property_id=report.property_id,
            reporter_id=report.reporter_id,
            reason=report.reason,
            details=report.details,
            status=report.status,
            created_at=report.created_at,
        )

    def report_property(self, property_id: int, user_id: int, req: CreateReportRequest) -> ReportResponse:
        prop = self._props.get_by_id(property_id)
        if prop is None:
            raise not_found("Property", property_id)
        if prop.host_id == user_id:
            raise bad_request("No puedes reportar tu propia propiedad")
        if self._repo.has_reported(property_id, user_id):
            raise conflict("Ya reportaste esta propiedad")

        report = self._repo.create(
            PropertyReport(
                id=self._repo.next_id(),
                property_id=property_id,
                reporter_id=user_id,
                reason=req.reason.strip(),
                details=(req.details or "").strip() or None,
                status="open",
                created_at=_now(),
            )
        )
        return self._to_response(report)

    def list_reports(self) -> list[ReportResponse]:
        return [self._to_response(r) for r in self._repo.get_all()]
