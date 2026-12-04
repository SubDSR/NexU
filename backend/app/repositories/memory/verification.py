from __future__ import annotations
from app.models.verification import Verification


class MemoryVerificationRepository:
    def __init__(self) -> None:
        self._store: dict[int, Verification] = {}

    def next_id(self) -> int:
        return max(self._store.keys(), default=0) + 1

    def create(self, verification: Verification) -> Verification:
        self._store[verification.id] = verification
        return verification

    def get_by_id(self, verification_id: int) -> Verification | None:
        return self._store.get(verification_id)

    def get_by_user_id(self, user_id: int) -> list[Verification]:
        return [v for v in self._store.values() if v.user_id == user_id]

    def get_by_status(self, status: str | None) -> list[Verification]:
        items = [v for v in self._store.values() if status is None or v.status == status]
        return sorted(items, key=lambda v: v.created_at)

    def has_approved(self, user_id: int) -> bool:
        return any(v.status == "approved" for v in self._store.values() if v.user_id == user_id)

    def set_decision(self, verification_id: int, status: str, review_note: str | None, reviewed_at: str) -> Verification | None:
        v = self._store.get(verification_id)
        if v is None:
            return None
        v.status, v.review_note, v.reviewed_at = status, review_note, reviewed_at
        return v
