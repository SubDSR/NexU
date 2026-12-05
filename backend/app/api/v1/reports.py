from __future__ import annotations
from fastapi import APIRouter, Depends
from app.api.deps import (
    get_current_user_id, get_property_repo, get_report_repo, require_admin,
)
from app.repositories.base import PropertyRepository, ReportRepository
from app.schemas.report import CreateReportRequest, ReportResponse
from app.services.report import ReportService

router = APIRouter(tags=["reports"])


def _svc(
    repo: ReportRepository = Depends(get_report_repo),
    props: PropertyRepository = Depends(get_property_repo),
) -> ReportService:
    return ReportService(repo, props)


@router.post("/properties/{property_id}/report", response_model=ReportResponse, status_code=201)
def report_property(
    property_id: int,
    body: CreateReportRequest,
    me: int = Depends(get_current_user_id),
    svc: ReportService = Depends(_svc),
) -> ReportResponse:
    """Reporta un anuncio sospechoso o inapropiado."""
    return svc.report_property(property_id, me, body)


@router.get("/admin/reports", response_model=list[ReportResponse], dependencies=[Depends(require_admin)])
def list_reports(
    svc: ReportService = Depends(_svc),
) -> list[ReportResponse]:
    """Lista todos los reportes de propiedades para administración."""
    return svc.list_reports()
