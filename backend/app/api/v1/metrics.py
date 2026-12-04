from __future__ import annotations
from fastapi import APIRouter, Depends
from app.api.deps import get_booking_repo, get_conversation_repo, get_current_user_id, get_property_repo
from app.repositories.base import BookingRepository, ConversationRepository, PropertyRepository
from app.schemas.metrics import PilotMetricsResponse
from app.services.metrics import MetricsService

router = APIRouter(tags=["metrics"])


@router.get("/metrics/pilot", response_model=PilotMetricsResponse)
def pilot_metrics(
    _: int = Depends(get_current_user_id),
    props: PropertyRepository = Depends(get_property_repo),
    bookings: BookingRepository = Depends(get_booking_repo),
    convos: ConversationRepository = Depends(get_conversation_repo),
) -> PilotMetricsResponse:
    """Métricas agregadas del piloto: cuartos verificados y conversión de chats a reservas cerradas."""
    return MetricsService(props, bookings, convos).pilot()
