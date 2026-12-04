from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from app.api.deps import (
    get_current_user_id, get_notification_repo, get_property_repo, get_user_repo,
    get_verification_repo, require_admin,
)
from app.repositories.base import NotificationRepository, PropertyRepository, UserRepository, VerificationRepository
from app.schemas.verification import (
    AdminVerificationResponse, CreateVerificationRequest, ReviewVerificationRequest, VerificationResponse,
)
from app.services.verification import VerificationService

router = APIRouter(tags=["verifications"])


def _svc(
    repo: VerificationRepository = Depends(get_verification_repo),
    props: PropertyRepository = Depends(get_property_repo),
    users: UserRepository = Depends(get_user_repo),
    notifs: NotificationRepository = Depends(get_notification_repo),
) -> VerificationService:
    return VerificationService(repo, props, users, notifs)


@router.post("/verifications", response_model=VerificationResponse, status_code=201)
def request_verification(
    body: CreateVerificationRequest,
    me: int = Depends(get_current_user_id),
    svc: VerificationService = Depends(_svc),
) -> VerificationResponse:
    """El propietario solicita verificar su identidad (DNI) y una de sus propiedades."""
    return svc.request(me, body)


@router.get("/verifications/me", response_model=list[VerificationResponse])
def my_verifications(
    me: int = Depends(get_current_user_id),
    svc: VerificationService = Depends(_svc),
) -> list[VerificationResponse]:
    return svc.mine(me)


@router.get("/admin/verifications", response_model=list[AdminVerificationResponse], dependencies=[Depends(require_admin)])
def list_verifications(
    status: str | None = Query(None),
    svc: VerificationService = Depends(_svc),
) -> list[AdminVerificationResponse]:
    return svc.list_for_review(status)


@router.patch("/admin/verifications/{verification_id}", response_model=AdminVerificationResponse, dependencies=[Depends(require_admin)])
def review_verification(
    verification_id: int,
    body: ReviewVerificationRequest,
    svc: VerificationService = Depends(_svc),
) -> AdminVerificationResponse:
    return svc.review(verification_id, body)
