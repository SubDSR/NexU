from __future__ import annotations
from datetime import datetime
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.models.notification import Notification
from app.models.verification import Verification
from app.repositories.base import (
    NotificationRepository, PropertyRepository, UserRepository, VerificationRepository,
)
from app.schemas.verification import (
    AdminVerificationResponse, CreateVerificationRequest, ReviewVerificationRequest, VerificationResponse,
)


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


class VerificationService:
    def __init__(self, repo: VerificationRepository, props: PropertyRepository,
                 users: UserRepository, notifs: NotificationRepository) -> None:
        self._repo = repo
        self._props = props
        self._users = users
        self._notifs = notifs

    def _title(self, property_id: int) -> str | None:
        p = self._props.get_by_id(property_id)
        return p.title if p else None

    def _mine(self, v: Verification) -> VerificationResponse:
        return VerificationResponse(
            id=v.id, property_id=v.property_id, property_title=self._title(v.property_id),
            dni_masked="••••" + v.dni[-4:], evidence_url=v.evidence_url, notes=v.notes,
            status=v.status, review_note=v.review_note, created_at=v.created_at, reviewed_at=v.reviewed_at,
        )

    def _admin(self, v: Verification) -> AdminVerificationResponse:
        u = self._users.get_by_id(v.user_id)
        return AdminVerificationResponse(
            id=v.id, user_id=v.user_id,
            host_name=f"{u.first_name} {u.last_name}" if u else "—", host_email=u.email if u else "—",
            property_id=v.property_id, property_title=self._title(v.property_id), dni=v.dni,
            evidence_url=v.evidence_url, notes=v.notes, status=v.status, review_note=v.review_note,
            created_at=v.created_at, reviewed_at=v.reviewed_at,
        )

    # ── Propietario ──────────────────────────────────────────────────────────

    def request(self, user_id: int, req: CreateVerificationRequest) -> VerificationResponse:
        user = self._users.get_by_id(user_id)
        if user is None or user.role not in ("host", "both"):
            raise forbidden("Solo los propietarios pueden solicitar la verificación")
        prop = self._props.get_by_id(req.property_id)
        if prop is None:
            raise not_found("Property", req.property_id)
        if prop.host_id != user_id:
            raise forbidden("Solo puedes verificar propiedades tuyas")
        existing = self._repo.get_by_user_id(user_id)
        if any(v.status == "approved" for v in existing):
            raise conflict("Tu identidad ya está verificada")
        if any(v.status == "pending" for v in existing):
            raise conflict("Ya tienes una solicitud en revisión")
        v = self._repo.create(Verification(
            id=self._repo.next_id(), user_id=user_id, property_id=req.property_id, dni=req.dni,
            evidence_url=req.evidence_url, notes=(req.notes or "").strip() or None,
            status="pending", created_at=_now(),
        ))
        return self._mine(v)

    def mine(self, user_id: int) -> list[VerificationResponse]:
        return [self._mine(v) for v in sorted(self._repo.get_by_user_id(user_id), key=lambda v: v.id, reverse=True)]

    # ── Equipo de revisión ───────────────────────────────────────────────────

    def list_for_review(self, status: str | None) -> list[AdminVerificationResponse]:
        if status not in (None, "pending", "approved", "rejected"):
            raise bad_request("status debe ser pending, approved o rejected")
        return [self._admin(v) for v in self._repo.get_by_status(status)]

    def review(self, verification_id: int, req: ReviewVerificationRequest) -> AdminVerificationResponse:
        v = self._repo.get_by_id(verification_id)
        if v is None:
            raise not_found("Verification", verification_id)
        if v.status != "pending":
            raise conflict("Esta solicitud ya fue resuelta")
        note = (req.note or "").strip() or None
        if req.decision == "rejected" and not note:
            raise bad_request("Indica el motivo del rechazo para que el propietario pueda corregirlo")
        v = self._repo.set_decision(verification_id, req.decision, note, _now())
        assert v is not None
        if req.decision == "approved":
            self._props.set_verified_host(v.user_id, True)
            title, msg = "Tu identidad fue verificada", "Tus propiedades ya muestran el sello de propietario verificado."
        else:
            title, msg = "Tu verificación necesita cambios", f"No pudimos verificarte: {note}"
        self._notifs.create(Notification(
            id=self._notifs.next_id(), user_id=v.user_id, type=f"verification_{req.decision}",
            title=title, message=msg, read=False, created_at=_now(),
        ))
        return self._admin(v)
