from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from app.schemas.review import ReviewResponse, CreateReviewRequest
from app.services.review import ReviewService
from app.api.deps import (
    get_review_repo, get_user_repo, get_booking_repo, get_property_repo, get_notification_repo, get_current_user_id,
)
from app.repositories.base import (
    ReviewRepository, UserRepository, BookingRepository, PropertyRepository, NotificationRepository,
)

router = APIRouter(tags=["reviews"])


def _get_service(
    review_repo: ReviewRepository = Depends(get_review_repo),
    user_repo: UserRepository = Depends(get_user_repo),
    booking_repo: BookingRepository = Depends(get_booking_repo),
    property_repo: PropertyRepository = Depends(get_property_repo),
    notif_repo: NotificationRepository = Depends(get_notification_repo),
) -> ReviewService:
    return ReviewService(review_repo, user_repo, booking_repo, property_repo, notif_repo)


@router.get("/properties/{property_id}/reviews", response_model=list[ReviewResponse])
def get_reviews_by_property(
    property_id: int,
    svc: ReviewService = Depends(_get_service),
) -> list[ReviewResponse]:
    return svc.get_by_property_id(property_id)


@router.post("/properties/{property_id}/reviews", response_model=ReviewResponse, status_code=201)
def create_review(
    property_id: int,
    body: CreateReviewRequest,
    me: int = Depends(get_current_user_id),
    svc: ReviewService = Depends(_get_service),
) -> ReviewResponse:
    """El estudiante reseña una propiedad de una reserva completada suya (una reseña por reserva)."""
    return svc.create(property_id, me, body)


@router.get("/reviews", response_model=list[ReviewResponse])
def get_reviews_by_property_ids(
    property_ids: str = Query(..., alias="propertyIds", description="Comma-separated property IDs, e.g. 1,2,3"),
    svc: ReviewService = Depends(_get_service),
) -> list[ReviewResponse]:
    ids = [int(i.strip()) for i in property_ids.split(",") if i.strip().isdigit()]
    return svc.get_by_property_ids(ids)
