from __future__ import annotations
from datetime import date, datetime
from app.repositories.base import (
    ReviewRepository, UserRepository, BookingRepository, PropertyRepository, NotificationRepository,
)
from app.models.notification import Notification
from app.models.review import Review
from app.schemas.review import ReviewResponse, CreateReviewRequest
from app.core.exceptions import not_found, forbidden, bad_request, conflict


def _enrich(review_repo: ReviewRepository, user_repo: UserRepository, property_id: int) -> list[ReviewResponse]:
    reviews = review_repo.get_by_property_id(property_id)
    result = []
    for r in reviews:
        user = user_repo.get_by_id(r.reviewer_id)
        if user is None:
            continue
        result.append(ReviewResponse(
            id=r.id,
            property_id=r.property_id,
            booking_id=r.booking_id,
            reviewer_id=r.reviewer_id,
            reviewer_first_name=user.first_name,
            reviewer_last_name=user.last_name,
            reviewer_avatar=user.avatar_url,
            rating=r.rating,
            comment=r.comment,
            created_at=r.created_at,
        ))
    return result


class ReviewService:
    def __init__(
        self,
        review_repo: ReviewRepository,
        user_repo: UserRepository,
        booking_repo: BookingRepository | None = None,
        property_repo: PropertyRepository | None = None,
        notif_repo: NotificationRepository | None = None,
    ) -> None:
        self._reviews = review_repo
        self._users = user_repo
        self._bookings = booking_repo
        self._props = property_repo
        self._notifs = notif_repo

    def create(self, property_id: int, user_id: int, req: CreateReviewRequest) -> ReviewResponse:
        """Solo el estudiante de una reserva COMPLETADA de esa propiedad puede reseñarla, una vez."""
        if self._bookings is None or self._props is None:
            raise bad_request("Reseñas no disponibles")
        prop = self._props.get_by_id(property_id)
        if prop is None:
            raise not_found("Property", property_id)
        booking = self._bookings.get_by_id(req.booking_id)
        if booking is None or booking.property_id != property_id:
            raise not_found("Booking", req.booking_id)
        if booking.tenant_id != user_id:
            raise forbidden("Solo puedes reseñar tus propias reservas")
        if booking.status != "completed":
            raise bad_request("Solo puedes reseñar una reserva completada")
        if any(r.booking_id == booking.id for r in self._reviews.get_by_property_id(property_id)):
            raise conflict("Esta reserva ya tiene una reseña")
        review = Review(
            id=self._reviews.next_id(), property_id=property_id, booking_id=booking.id,
            reviewer_id=user_id, rating=req.rating, comment=req.comment.strip(),
            created_at=date.today().isoformat(),
        )
        self._reviews.create(review)
        user = self._users.get_by_id(user_id)
        if self._notifs is not None and user is not None:
            self._notifs.create(Notification(
                id=self._notifs.next_id(), user_id=prop.host_id, type="new_review",
                title="Nueva reseña de tu propiedad",
                message=f"{user.first_name} {user.last_name} dejó una reseña de {req.rating} "
                        f"{'estrella' if req.rating == 1 else 'estrellas'} en {prop.title}.",
                read=False, created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            ))
        return ReviewResponse(
            id=review.id, property_id=review.property_id, booking_id=review.booking_id,
            reviewer_id=review.reviewer_id,
            reviewer_first_name=user.first_name if user else "", reviewer_last_name=user.last_name if user else "",
            reviewer_avatar=user.avatar_url if user else "", rating=review.rating,
            comment=review.comment, created_at=review.created_at,
        )

    def get_by_property_id(self, property_id: int) -> list[ReviewResponse]:
        return _enrich(self._reviews, self._users, property_id)

    def get_by_property_ids(self, property_ids: list[int]) -> list[ReviewResponse]:
        raw = self._reviews.get_by_property_ids(property_ids)
        result = []
        for r in raw:
            user = self._users.get_by_id(r.reviewer_id)
            if user is None:
                continue
            result.append(ReviewResponse(
                id=r.id,
                property_id=r.property_id,
                booking_id=r.booking_id,
                reviewer_id=r.reviewer_id,
                reviewer_first_name=user.first_name,
                reviewer_last_name=user.last_name,
                reviewer_avatar=user.avatar_url,
                rating=r.rating,
                comment=r.comment,
                created_at=r.created_at,
            ))
        return result
