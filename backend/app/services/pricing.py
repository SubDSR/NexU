"""Modelo de ingresos de NexU: el estudiante no paga comisión; el propietario paga
una comisión única por reserva concretada (propuesta, diapositiva 11)."""
from __future__ import annotations

HOST_COMMISSION_RATE = 0.10


def booking_amounts(price_per_month: float, duration_months: int) -> tuple[float, float]:
    """Devuelve (comisión_del_propietario, total_que_paga_el_estudiante)."""
    subtotal = round(price_per_month * duration_months, 2)
    return round(subtotal * HOST_COMMISSION_RATE, 2), subtotal
