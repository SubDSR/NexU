from __future__ import annotations
import hmac
from fastapi import Depends, Header, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import verify_access_token, verify_refresh_token
from app.config import settings
from app.core.exceptions import unauthorized, forbidden
from app.repositories.base import (
    UserRepository, PropertyRepository, BookingRepository,
    ReviewRepository, NotificationRepository, ConversationRepository, AmenityRepository,
    ConnectionRequestRepository, FavoriteRepository, VerificationRepository,
)
from app.services.storage import StorageRepository

_bearer = HTTPBearer()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> int:
    user_id = verify_access_token(credentials.credentials)
    if user_id is None:
        raise unauthorized("Invalid or expired access token")
    return user_id


def get_refresh_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> int:
    user_id = verify_refresh_token(credentials.credentials)
    if user_id is None:
        raise unauthorized("Invalid or expired refresh token")
    return user_id


def get_user_repo(request: Request) -> UserRepository:
    return request.app.state.user_repo  # type: ignore[no-any-return]


def get_property_repo(request: Request) -> PropertyRepository:
    return request.app.state.property_repo  # type: ignore[no-any-return]


def get_booking_repo(request: Request) -> BookingRepository:
    return request.app.state.booking_repo  # type: ignore[no-any-return]


def get_review_repo(request: Request) -> ReviewRepository:
    return request.app.state.review_repo  # type: ignore[no-any-return]


def get_notification_repo(request: Request) -> NotificationRepository:
    return request.app.state.notification_repo  # type: ignore[no-any-return]


def get_conversation_repo(request: Request) -> ConversationRepository:
    return request.app.state.conversation_repo  # type: ignore[no-any-return]


def get_amenity_repo(request: Request) -> AmenityRepository:
    return request.app.state.amenity_repo  # type: ignore[no-any-return]


def get_connection_request_repo(request: Request) -> ConnectionRequestRepository:
    return request.app.state.connection_request_repo  # type: ignore[no-any-return]


def get_storage_repo(request: Request) -> StorageRepository:
    return request.app.state.storage_repo  # type: ignore[no-any-return]


def get_favorite_repo(request: Request) -> FavoriteRepository:
    return request.app.state.favorite_repo  # type: ignore[no-any-return]


def get_verification_repo(request: Request) -> VerificationRepository:
    return request.app.state.verification_repo  # type: ignore[no-any-return]


def require_admin(x_admin_key: str | None = Header(default=None)) -> None:
    """Panel interno del equipo: clave en el entorno (ADMIN_API_KEY). Vacía = deshabilitado."""
    expected = settings.admin_api_key
    if not expected:
        raise forbidden("El panel de administración está deshabilitado")
    if x_admin_key is None or not hmac.compare_digest(x_admin_key.encode(), expected.encode()):
        raise forbidden("Clave de administración inválida")
