from __future__ import annotations
from datetime import date, datetime, timezone
from app.services.pricing import booking_amounts
from app.services.user import build_conversation_response
from app.repositories.base import (
    BookingRepository, PropertyRepository, UserRepository, NotificationRepository, ConversationRepository,
)
from app.models.booking import Booking
from app.models.conversation import Conversation, Message
from app.models.notification import Notification
from app.schemas.booking import BookingResponse, CreateBookingRequest
from app.schemas.review import ConversationResponse
from app.core.exceptions import not_found, bad_request, forbidden

_VALID_STATUSES = {"pending", "confirmed", "completed", "cancelled"}


def _to_response(
    b: Booking,
    property_repo: PropertyRepository | None = None,
    user_repo: UserRepository | None = None,
) -> BookingResponse:
    prop_title: str | None = None
    prop_image: str | None = None
    if property_repo is not None:
        prop = property_repo.get_by_id(b.property_id)
        if prop is not None:
            prop_title = prop.title
            prop_image = prop.images[0] if prop.images else None

    tenant_first_name: str | None = None
    tenant_last_name: str | None = None
    tenant_email: str | None = None
    if user_repo is not None:
        tenant = user_repo.get_by_id(b.tenant_id)
        if tenant is not None:
            tenant_first_name = tenant.first_name
            tenant_last_name = tenant.last_name
            # Contacto protegido: el correo solo se revela con la reserva confirmada/completada.
            if b.status in ("confirmed", "completed"):
                tenant_email = tenant.email

    return BookingResponse(
        id=b.id,
        property_id=b.property_id,
        property_title=prop_title,
        property_image=prop_image,
        tenant_id=b.tenant_id,
        tenant_first_name=tenant_first_name,
        tenant_last_name=tenant_last_name,
        tenant_email=tenant_email,
        host_id=b.host_id,
        start_month=b.start_month,
        duration_months=b.duration_months,
        resident_count=b.resident_count,
        price_per_month=b.price_per_month,
        service_fee=b.service_fee,
        total_amount=b.total_amount,
        currency=b.currency,
        status=b.status,
        guest_message=b.guest_message,
        host_note=b.host_note,
        created_at=b.created_at,
    )


class BookingService:
    def __init__(
        self,
        booking_repo: BookingRepository,
        property_repo: PropertyRepository | None = None,
        user_repo: UserRepository | None = None,
        notif_repo: NotificationRepository | None = None,
        convo_repo: ConversationRepository | None = None,
    ) -> None:
        self._bookings = booking_repo
        self._properties = property_repo
        self._users = user_repo
        self._notifs = notif_repo
        self._convos = convo_repo

    def _notify(self, user_id: int, type_: str, title: str, message: str) -> None:
        if self._notifs is None:
            return
        self._notifs.create(Notification(
            id=self._notifs.next_id(), user_id=user_id, type=type_, title=title, message=message,
            read=False, created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        ))

    def get_by_tenant(self, tenant_id: int) -> list[BookingResponse]:
        return [_to_response(b, self._properties, self._users) for b in self._bookings.get_by_tenant_id(tenant_id)]

    def get_by_host(self, host_id: int) -> list[BookingResponse]:
        return [_to_response(b, self._properties, self._users) for b in self._bookings.get_by_host_id(host_id)]

    def create(self, req: CreateBookingRequest, user_id: int) -> BookingResponse:
        if req.tenant_id != user_id:
            raise forbidden("No puedes crear reservas a nombre de otro usuario")
        prop = self._properties.get_by_id(req.property_id) if self._properties is not None else None
        if self._properties is not None:
            if prop is None:
                raise not_found("Property", req.property_id)
            if prop.host_id != req.host_id:
                raise bad_request("hostId no corresponde al propietario de la propiedad")
            if prop.host_id == user_id:
                raise bad_request("No puedes reservar tu propia propiedad")
        price = prop.price_per_month if prop is not None else req.price_per_month
        if price is None:
            raise bad_request("pricePerMonth es obligatorio")
        commission, total = booking_amounts(price, req.duration_months)
        new_id = self._bookings.next_id()
        booking = Booking(
            id=new_id,
            property_id=req.property_id,
            tenant_id=req.tenant_id,
            host_id=req.host_id,
            start_month=req.start_month,
            duration_months=req.duration_months,
            resident_count=req.resident_count,
            price_per_month=price,
            service_fee=commission,
            total_amount=total,
            currency=req.currency,
            status="pending",
            guest_message=req.guest_message,
            host_note=None,
            created_at=date.today().isoformat(),
        )
        self._bookings.create(booking)
        tenant = self._users.get_by_id(req.tenant_id) if self._users is not None else None
        who = f"{tenant.first_name} {tenant.last_name}" if tenant else "Un estudiante"
        title = prop.title if prop else f"la propiedad {req.property_id}"
        self._notify(
            req.host_id, "new_booking", "Nueva solicitud de reserva",
            f"{who} solicita {title} por {req.duration_months} "
            f"{'mes' if req.duration_months == 1 else 'meses'} desde {req.start_month}.",
        )
        return _to_response(booking, self._properties, self._users)

    def update_status(self, booking_id: int, status: str, user_id: int) -> None:
        if status not in _VALID_STATUSES:
            raise bad_request(f"status must be one of: {', '.join(sorted(_VALID_STATUSES))}")
        booking = self._bookings.get_by_id(booking_id)
        if booking is None:
            raise not_found("Booking", booking_id)
        if user_id == booking.host_id:
            pass  # el propietario puede mover la reserva a cualquier estado
        elif user_id == booking.tenant_id:
            if status != "cancelled":
                raise forbidden("El estudiante solo puede cancelar su reserva")
        else:
            raise forbidden("No tienes acceso a esta reserva")
        updated = self._bookings.update_status(booking_id, status)
        if updated is None:
            raise not_found("Booking", booking_id)
        if status == "confirmed" and user_id == booking.host_id:
            self._notify(booking.tenant_id, "booking_confirmed", "Reserva confirmada",
                         "El propietario confirmó tu reserva.")
        elif status == "cancelled" and user_id == booking.host_id:
            self._notify(booking.tenant_id, "booking_cancelled", "Reserva rechazada",
                         "El propietario rechazó tu solicitud de reserva.")

    def open_conversation(self, booking_id: int, user_id: int) -> ConversationResponse:
        """Abre o reutiliza el hilo de chat asociado a una reserva entre estudiante y propietario."""
        booking = self._bookings.get_by_id(booking_id)
        if booking is None:
            raise not_found("Booking", booking_id)
        if user_id not in (booking.host_id, booking.tenant_id):
            raise forbidden("No tienes acceso a esta reserva")
        if self._convos is None or self._users is None:
            raise bad_request("Servicio de mensajería no disponible")

        existing = next(
            (
                c for c in self._convos.get_by_user_id(user_id)
                if c.property_id == booking.property_id
                and set(c.participants) == {booking.tenant_id, booking.host_id}
            ),
            None,
        )
        if existing is None:
            now = datetime.now(timezone.utc).isoformat()
            initial_messages: list[Message] = []
            if booking.guest_message and booking.guest_message.strip():
                initial_messages.append(
                    Message(
                        id=self._convos.next_message_id(),
                        sender_id=booking.tenant_id,
                        text=booking.guest_message.strip(),
                        created_at=now,
                    )
                )
            existing = self._convos.create(
                Conversation(
                    id=self._convos.next_id(),
                    participants=[booking.tenant_id, booking.host_id],
                    property_id=booking.property_id,
                    messages=initial_messages,
                    last_message_at=now,
                )
            )
        return build_conversation_response(existing, self._users, self._properties, self._bookings)
