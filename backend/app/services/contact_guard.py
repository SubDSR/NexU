"""
Chat protegido: oculta teléfonos, correos y enlaces en los mensajes de una conversación
estudiante-propietario hasta que la reserva esté confirmada, para evitar la
desintermediación (cerrar el alquiler fuera de NexU).

Es un filtro de mejor esfuerzo: no detecta números escritos con palabras ("nueve ocho...")
ni contactos partidos en varios mensajes.
"""
from __future__ import annotations
import re

PHONE_PLACEHOLDER = "[teléfono oculto hasta confirmar la reserva]"
EMAIL_PLACEHOLDER = "[correo oculto hasta confirmar la reserva]"
LINK_PLACEHOLDER = "[enlace oculto hasta confirmar la reserva]"

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_LINK = re.compile(
    r"(?:https?://|www\.)\S+"
    r"|\b[a-z0-9-]+\.(?:com|pe|me|net|org|io|app|link|ly|co|info)\b(?:/\S*)?",
    re.IGNORECASE,
)
# 9+ dígitos con separadores opcionales (espacios, guiones, puntos, paréntesis, +51).
# Con 9 se evitan falsos positivos en fechas (2026-12-01 = 8 dígitos) y precios.
_PHONE = re.compile(r"(?<![\w])\+?\d(?:[\s().-]?\d){8,}(?![\w])")


def mask_contact(text: str) -> str:
    """Devuelve el texto con teléfonos, correos y enlaces reemplazados por marcadores."""
    text = _EMAIL.sub(EMAIL_PLACEHOLDER, text)
    text = _LINK.sub(LINK_PLACEHOLDER, text)
    return _PHONE.sub(PHONE_PLACEHOLDER, text)
