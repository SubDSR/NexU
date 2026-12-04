from __future__ import annotations
from app.repositories.base import BookingRepository, ConversationRepository, PropertyRepository
from app.schemas.metrics import PilotMetricsResponse

_CLOSED = ("confirmed", "completed")


class MetricsService:
    def __init__(self, property_repo: PropertyRepository, booking_repo: BookingRepository,
                 conversation_repo: ConversationRepository) -> None:
        self._props = property_repo
        self._bookings = booking_repo
        self._convos = conversation_repo

    def pilot(self) -> PilotMetricsResponse:
        active = self._props.get_all_active()
        verified = [p for p in active if p.verified_host]

        bookings = self._bookings.get_all()
        closed = [b for b in bookings if b.status in _CLOSED]
        closed_pairs = {(b.tenant_id, b.property_id) for b in closed}
        owners = {p.id: p.host_id for p in active}

        # Un "chat iniciado" = un par (estudiante, propiedad); se identifica al estudiante
        # como el participante que no es el propietario de la propiedad.
        started: set[tuple[int, int]] = set()
        for c in self._convos.get_all():
            if c.property_id is None:
                continue  # chats entre roommates no cuentan para la conversión
            host_id = owners.get(c.property_id)
            if host_id is None:
                prop = self._props.get_by_id(c.property_id)
                host_id = prop.host_id if prop else None
            tenants = [u for u in c.participants if u != host_id]
            if host_id is not None and len(tenants) == 1:
                started.add((tenants[0], c.property_id))

        converted = started & closed_pairs
        commission = sum(b.service_fee for b in bookings if b.status == "completed")
        return PilotMetricsResponse(
            active_rooms=len(active),
            verified_rooms=len(verified),
            verified_rate=round(len(verified) / len(active), 3) if active else 0.0,
            chats_started=len(started),
            chats_converted=len(converted),
            conversion_rate=round(len(converted) / len(started), 3) if started else 0.0,
            closed_bookings=len(closed),
            commission_earned=round(commission, 2),
        )
