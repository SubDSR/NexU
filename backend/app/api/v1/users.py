from __future__ import annotations
from fastapi import APIRouter, Depends
from app.schemas.user import PublicUserResponse, AuthUserResponse, ProfileUpdateRequest, PersonalInfoUpdateRequest, PreferencesUpdateRequest
from app.schemas.review import NotificationResponse, ConversationResponse, MessageResponse, SendMessageRequest, ContactHostRequest
from app.services.user import UserService
from app.api.deps import (
    get_user_repo, get_notification_repo, get_conversation_repo, get_property_repo, get_booking_repo, get_current_user_id,
)
from app.repositories.base import UserRepository, NotificationRepository, ConversationRepository, PropertyRepository, BookingRepository
from app.core.exceptions import forbidden

router = APIRouter(tags=["users"])


def _require_self(me: int, user_id: int) -> None:
    if me != user_id:
        raise forbidden("No puedes acceder a datos de otro usuario")


def _get_service(
    user_repo: UserRepository = Depends(get_user_repo),
    notif_repo: NotificationRepository = Depends(get_notification_repo),
    convo_repo: ConversationRepository = Depends(get_conversation_repo),
    property_repo: PropertyRepository = Depends(get_property_repo),
    booking_repo: BookingRepository = Depends(get_booking_repo),
) -> UserService:
    return UserService(user_repo, notif_repo, convo_repo, property_repo, booking_repo)


@router.get("/users/{user_id}", response_model=PublicUserResponse)
def get_user_profile(
    user_id: int,
    svc: UserService = Depends(_get_service),
) -> PublicUserResponse:
    return svc.get_public_profile(user_id)


@router.patch("/users/{user_id}/profile", response_model=AuthUserResponse)
def update_profile(
    user_id: int,
    body: ProfileUpdateRequest,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> AuthUserResponse:
    _require_self(me, user_id)
    return svc.update_profile(user_id, body)


@router.patch("/users/{user_id}/personal-info", response_model=AuthUserResponse)
def update_personal_info(
    user_id: int,
    body: PersonalInfoUpdateRequest,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> AuthUserResponse:
    _require_self(me, user_id)
    return svc.update_personal_info(user_id, body)


@router.patch("/users/{user_id}/preferences", response_model=AuthUserResponse)
def update_preferences(
    user_id: int,
    body: PreferencesUpdateRequest,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> AuthUserResponse:
    _require_self(me, user_id)
    return svc.update_preferences(user_id, body)


@router.get("/users/{user_id}/notifications", response_model=list[NotificationResponse])
def get_notifications(
    user_id: int,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> list[NotificationResponse]:
    _require_self(me, user_id)
    return svc.get_notifications(user_id)


@router.patch("/notifications/{notification_id}/read", status_code=204)
def mark_notification_read(
    notification_id: int,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> None:
    svc.mark_notification_read(notification_id, me)


@router.get("/users/{user_id}/conversations", response_model=list[ConversationResponse])
def get_conversations(
    user_id: int,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> list[ConversationResponse]:
    _require_self(me, user_id)
    return svc.get_conversations(user_id)


@router.post("/conversations/{conversation_id}/messages", response_model=MessageResponse, status_code=201)
def send_message(
    conversation_id: int,
    body: SendMessageRequest,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> MessageResponse:
    return svc.send_message(conversation_id, body, me)


@router.post("/properties/{property_id}/contact", response_model=ConversationResponse, status_code=201)
def contact_host(
    property_id: int,
    body: ContactHostRequest,
    me: int = Depends(get_current_user_id),
    svc: UserService = Depends(_get_service),
) -> ConversationResponse:
    """El estudiante escribe al propietario de una propiedad (crea o reutiliza la conversación)."""
    return svc.contact_host(property_id, me, body.text)
