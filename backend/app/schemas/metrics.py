from __future__ import annotations
from app.schemas.common import BaseSchema


class PilotMetricsResponse(BaseSchema):
    """Métricas del piloto (RF07): cuartos verificados y conversión de chats a reservas."""
    active_rooms: int
    verified_rooms: int
    verified_rate: float          # verified_rooms / active_rooms (0–1)
    chats_started: int            # pares estudiante–propiedad con al menos un chat iniciado
    chats_converted: int          # de esos, los que tienen una reserva confirmada o completada
    conversion_rate: float        # chats_converted / chats_started (0–1)
    closed_bookings: int          # reservas confirmadas o completadas
    commission_earned: float      # comisión de NexU (10%) sobre reservas completadas
