from __future__ import annotations
from app.repositories.base import UserRepository, NotificationRepository, ConversationRepository, PropertyRepository, BookingRepository
from app.models.user import LifestylePreferences
from app.models.notification import Notification
from app.services.contact_guard import mask_contact
from app.schemas.user import PublicUserResponse, AuthUserResponse, LifestylePreferencesSchema, ProfileUpdateRequest, PersonalInfoUpdateRequest, PreferencesUpdateRequest
from app.schemas.review import NotificationResponse, ConversationResponse, MessageResponse, SendMessageRequest, ParticipantInfo
from app.models.conversation import Conversation, Message
from app.core.exceptions import not_found, conflict, forbidden, bad_request
from app.services.auth import _to_auth_user
from datetime import datetime, timezone


def is_contact_unlocked(
    convo: Conversation,
    property_repo: PropertyRepository | None,
    booking_repo: BookingRepository | None,
) -> bool:
    """Los contactos se muestran solo si no es un chat de propiedad (roommates) o si hay
    una reserva confirmada/completada entre los dos participantes para esa propiedad."""
    if convo.property_id is None:
        return True
    if property_repo is None or booking_repo is None:
        return False
    prop = property_repo.get_by_id(convo.property_id)
    if prop is None or prop.host_id not in convo.participants:
        return False
    tenants = [p for p in convo.participants if p != prop.host_id]
    return any(
        b.property_id == convo.property_id and b.host_id == prop.host_id
        and b.status in ("confirmed", "completed")
        for t in tenants for b in booking_repo.get_by_tenant_id(t)
    )


def build_conversation_response(
    convo: Conversation,
    user_repo: UserRepository,
    property_repo: PropertyRepository | None = None,
    booking_repo: BookingRepository | None = None,
) -> ConversationResponse:
    """Construye la respuesta de conversación aplicando máscara de contacto si corresponde."""
    prop_title: str | None = None
    if property_repo is not None and convo.property_id is not None:
        prop = property_repo.get_by_id(convo.property_id)
        if prop is not None:
            prop_title = prop.title

    participants_info: list[ParticipantInfo] = []
    for pid in convo.participants:
        u = user_repo.get_by_id(pid)
        if u is not None:
            participants_info.append(ParticipantInfo(
                id=u.id,
                first_name=u.first_name,
                last_name=u.last_name,
                avatar_url=u.avatar_url,
            ))

    unlocked = is_contact_unlocked(convo, property_repo, booking_repo)
    return ConversationResponse(
        id=convo.id,
        participants=convo.participants,
        participants_info=participants_info,
        property_id=convo.property_id,
        property_title=prop_title,
        messages=[
            MessageResponse(
                id=m.id,
                sender_id=m.sender_id,
                text=m.text if unlocked else mask_contact(m.text),
                created_at=m.created_at,
            )
            for m in convo.messages
        ],
        last_message_at=convo.last_message_at,
        contact_protected=not unlocked,
    )


class UserService:
    def __init__(
        self,
        user_repo: UserRepository,
        notif_repo: NotificationRepository,
        convo_repo: ConversationRepository,
        property_repo: PropertyRepository | None = None,
        booking_repo: BookingRepository | None = None,
    ) -> None:
        self._users = user_repo
        self._notifs = notif_repo
        self._convos = convo_repo
        self._properties = property_repo
        self._bookings = booking_repo

    def get_public_profile(self, user_id: int) -> PublicUserResponse:
        user = self._users.get_by_id(user_id)
        if user is None:
            raise not_found("User", user_id)
        return PublicUserResponse(
            id=user.id, first_name=user.first_name, last_name=user.last_name, role=user.role,
            avatar_url=user.avatar_url, bio=user.bio, created_at=user.created_at,
        )

    def _contact_unlocked(self, convo: Conversation) -> bool:
        return is_contact_unlocked(convo, self._properties, self._bookings)

    def _notify_message(self, recipient_ids: list[int], sender_id: int, title: str, text: str) -> None:
        sender = self._users.get_by_id(sender_id)
        sender_name = sender.first_name if sender is not None else "Un usuario"
        preview = text if len(text) <= 90 else f"{text[:87]}..."
        now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        for rid in recipient_ids:
            if rid == sender_id:
                continue
            self._notifs.create(Notification(
                id=self._notifs.next_id(),
                user_id=rid,
                type="new_message",
                title=title,
                message=f"{sender_name}: {preview}",
                read=False,
                created_at=now,
            ))

    def update_profile(self, user_id: int, req: ProfileUpdateRequest) -> AuthUserResponse:
        user = self._users.update_profile(user_id, req.first_name, req.last_name, req.phone, req.bio)
        if user is None:
            raise not_found("User", user_id)
        return _to_auth_user(user)

    def update_personal_info(self, user_id: int, req: PersonalInfoUpdateRequest) -> AuthUserResponse:
        existing = self._users.get_by_email(str(req.email))
        if existing and existing.id != user_id:
            raise conflict("Email already in use by another account")
        user = self._users.update_personal_info(user_id, str(req.email), req.phone)
        if user is None:
            raise not_found("User", user_id)
        return _to_auth_user(user)

    def update_preferences(self, user_id: int, req: PreferencesUpdateRequest) -> AuthUserResponse:
        prefs = LifestylePreferences(
            sleep_schedule=req.lifestyle_preferences.sleep_schedule,
            study_habits=req.lifestyle_preferences.study_habits,
            noise_level=req.lifestyle_preferences.noise_level,
            cleanliness=req.lifestyle_preferences.cleanliness,
            guests_policy=req.lifestyle_preferences.guests_policy,
            smoking_policy=req.lifestyle_preferences.smoking_policy,
            pets_policy=req.lifestyle_preferences.pets_policy,
            target_university=req.lifestyle_preferences.target_university,
            max_monthly_budget=req.lifestyle_preferences.max_monthly_budget,
        )
        user = self._users.update_preferences(user_id, prefs)
        if user is None:
            raise not_found("User", user_id)
        return _to_auth_user(user)

    def get_notifications(self, user_id: int) -> list[NotificationResponse]:
        return [
            NotificationResponse(
                id=n.id,
                user_id=n.user_id,
                type=n.type,
                title=n.title,
                message=n.message,
                read=n.read,
                created_at=n.created_at,
            )
            for n in self._notifs.get_by_user_id(user_id)
        ]

    def mark_notification_read(self, notification_id: int, user_id: int) -> None:
        # Solo se pueden marcar las propias; una ajena responde 404 para no revelar que existe.
        if notification_id not in {n.id for n in self._notifs.get_by_user_id(user_id)}:
            raise not_found("Notification", notification_id)
        if self._notifs.mark_read(notification_id) is None:
            raise not_found("Notification", notification_id)

    def get_conversations(self, user_id: int) -> list[ConversationResponse]:
        convos = self._convos.get_by_user_id(user_id)
        return [
            build_conversation_response(c, self._users, self._properties, self._bookings)
            for c in convos
        ]

    def send_message(self, conversation_id: int, req: SendMessageRequest, user_id: int) -> MessageResponse:
        convo = self._convos.get_by_id(conversation_id)
        if convo is None:
            raise not_found("Conversation", conversation_id)
        if user_id not in convo.participants:
            raise forbidden("No participas en esta conversación")
        if req.sender_id != user_id:
            raise forbidden("senderId debe ser el usuario autenticado")
        now = datetime.now(timezone.utc).isoformat()
        msg = Message(
            id=self._convos.next_message_id(),
            sender_id=user_id,
            text=req.text,
            created_at=now,
        )
        self._convos.add_message(conversation_id, msg)
        unlocked = self._contact_unlocked(convo)
        shown = msg.text if unlocked else mask_contact(msg.text)
        self._notify_message(convo.participants, user_id, "Nuevo mensaje", shown)
        return MessageResponse(id=msg.id, sender_id=msg.sender_id, text=shown, created_at=msg.created_at)

    def contact_host(self, property_id: int, user_id: int, text: str) -> ConversationResponse:
        """Abre (o reutiliza) la conversación estudiante-propietario de una propiedad y envía el primer mensaje."""
        text = text.strip()
        if not text:
            raise bad_request("El mensaje no puede estar vacío")
        prop = self._properties.get_by_id(property_id) if self._properties is not None else None
        if prop is None:
            raise not_found("Property", property_id)
        if prop.host_id == user_id:
            raise bad_request("No puedes escribirte a ti mismo")
        now = datetime.now(timezone.utc).isoformat()
        existing = next(
            (c for c in self._convos.get_by_user_id(user_id)
             if c.property_id == property_id and set(c.participants) == {user_id, prop.host_id}),
            None,
        )
        msg = Message(id=self._convos.next_message_id(), sender_id=user_id, text=text, created_at=now)
        if existing is not None:
            convo_id = existing.id
            self._convos.add_message(convo_id, msg)
        else:
            convo_id = self._convos.next_id()
            self._convos.create(Conversation(
                id=convo_id, participants=[user_id, prop.host_id], property_id=property_id,
                messages=[msg], last_message_at=now,
            ))
        convo = next(c for c in self._convos.get_by_user_id(user_id) if c.id == convo_id)
        shown = msg.text if self._contact_unlocked(convo) else mask_contact(msg.text)
        self._notify_message([prop.host_id], user_id, "Nuevo mensaje de estudiante", shown)
        return build_conversation_response(convo, self._users, self._properties, self._bookings)
