"""
Repositorios SQL (SQLAlchemy Core). Implementan los mismos Protocols que los de
memoria, así que servicios y routers no cambian. Cada método usa una conexión/
transacción corta.
"""
from __future__ import annotations
from datetime import datetime
from typing import Any
from sqlalchemy import Engine, Table, func, select
from sqlalchemy.exc import IntegrityError
from app.db import tables as t
from app.core.security_features import SECURITY_AMENITIES
from app.models.amenity import Amenity, AmenityCategory
from app.models.booking import Booking
from app.models.connection_request import ConnectionRequest
from app.models.conversation import Conversation, Message
from app.models.notification import Notification
from app.models.property import Property
from app.models.review import Review
from app.models.user import LifestylePreferences, User
from app.models.verification import Verification
from app.models.report import PropertyReport


class _Base:
    table: Table

    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def _all(self, stmt: Any) -> list[dict]:
        with self.engine.connect() as c:
            return [dict(r) for r in c.execute(stmt).mappings()]

    def _one(self, stmt: Any) -> dict | None:
        with self.engine.connect() as c:
            row = c.execute(stmt).mappings().first()
            return dict(row) if row else None

    def _insert(self, data: dict) -> None:
        with self.engine.begin() as c:
            c.execute(self.table.insert().values(**data))

    def _update(self, row_id: int, values: dict) -> bool:
        with self.engine.begin() as c:
            return c.execute(self.table.update().where(self.table.c.id == row_id).values(**values)).rowcount > 0

    def next_id(self) -> int:
        with self.engine.connect() as c:
            return (c.scalar(select(func.max(self.table.c.id))) or 0) + 1


class PostgresUserRepository(_Base):
    table = t.users

    def get_by_id(self, user_id: int) -> User | None:
        row = self._one(select(t.users).where(t.users.c.id == user_id))
        return User(**row) if row else None

    def get_by_email(self, email: str) -> User | None:
        row = self._one(select(t.users).where(t.users.c.email == email))
        return User(**row) if row else None

    def get_all(self) -> list[User]:
        return [User(**r) for r in self._all(select(t.users).order_by(t.users.c.id))]

    def create(self, user: User) -> User:
        self._insert(user.model_dump())
        return user

    def _patch(self, user_id: int, values: dict) -> User | None:
        return self.get_by_id(user_id) if self._update(user_id, values) else None

    def update_profile(self, user_id: int, first_name: str, last_name: str, phone: str, bio: str) -> User | None:
        return self._patch(user_id, {"first_name": first_name, "last_name": last_name, "phone": phone, "bio": bio})

    def update_personal_info(self, user_id: int, email: str, phone: str) -> User | None:
        return self._patch(user_id, {"email": email, "phone": phone})

    def update_preferences(self, user_id: int, prefs: LifestylePreferences) -> User | None:
        return self._patch(user_id, {"lifestyle_preferences": prefs.model_dump()})


class PostgresPropertyRepository(_Base):
    table = t.properties

    def get_by_id(self, property_id: int) -> Property | None:
        row = self._one(select(t.properties).where(t.properties.c.id == property_id))
        return Property(**row) if row else None

    def get_all_active(self) -> list[Property]:
        stmt = select(t.properties).where(t.properties.c.status == "active").order_by(t.properties.c.id)
        return [Property(**r) for r in self._all(stmt)]

    def get_by_host_id(self, host_id: int) -> list[Property]:
        stmt = select(t.properties).where(t.properties.c.host_id == host_id).order_by(t.properties.c.id)
        return [Property(**r) for r in self._all(stmt)]

    def search(
        self,
        district: str | None = None,
        room_type: str | None = None,
        nearest_university: str | None = None,
        min_price_per_month: float | None = None,
        max_price_per_month: float | None = None,
        capacity: int | None = None,
        amenities: list[str] | None = None,
        query: str | None = None,
        pets_allowed: bool | None = None,
        quiet_hours: bool | None = None,
        has_workspace: bool | None = None,
        max_distance_minutes: int | None = None,
        has_security: bool | None = None,
    ) -> list[Property]:
        c = t.properties.c
        stmt = select(t.properties).where(c.status == "active").order_by(c.id)
        if district:
            stmt = stmt.where(c.district.ilike(f"%{district}%"))
        if room_type:
            stmt = stmt.where(c.room_type == room_type)
        if nearest_university:
            stmt = stmt.where(c.nearest_university == nearest_university)
        if min_price_per_month is not None:
            stmt = stmt.where(c.price_per_month >= min_price_per_month)
        if max_price_per_month is not None:
            stmt = stmt.where(c.price_per_month <= max_price_per_month)
        if capacity is not None:
            stmt = stmt.where(c.capacity >= capacity)
        if max_distance_minutes is not None:
            stmt = stmt.where(c.distance_to_university_minutes <= max_distance_minutes)
        if query:
            like = f"%{query}%"
            stmt = stmt.where(
                c.title.ilike(like) | c.district.ilike(like)
                | c.nearest_university.ilike(like) | c.description.ilike(like)
            )
        results = [Property(**r) for r in self._all(stmt)]

        # Amenities viven en una columna JSON: se filtran en Python (portable entre motores).
        required = list(amenities or [])
        if pets_allowed is True:
            required.append("PETS_ALLOWED")
        if quiet_hours is True:
            required.append("QUIET_HOURS")
        if has_workspace is True:
            required.append("WORKSPACE")
        if required:
            results = [p for p in results if all(a in p.amenities for a in required)]
        if has_security is True:
            results = [p for p in results if SECURITY_AMENITIES & set(p.amenities)]
        return results

    def set_verified_host(self, host_id: int, value: bool) -> None:
        with self.engine.begin() as c:
            c.execute(t.properties.update().where(t.properties.c.host_id == host_id).values(verified_host=value))

    def create(self, prop: Property) -> Property:
        self._insert(prop.model_dump())
        return prop


class PostgresBookingRepository(_Base):
    table = t.bookings

    def get_all(self) -> list[Booking]:
        return [Booking(**r) for r in self._all(select(t.bookings).order_by(t.bookings.c.id))]

    def get_by_tenant_id(self, tenant_id: int) -> list[Booking]:
        stmt = select(t.bookings).where(t.bookings.c.tenant_id == tenant_id).order_by(t.bookings.c.id)
        return [Booking(**r) for r in self._all(stmt)]

    def get_by_host_id(self, host_id: int) -> list[Booking]:
        stmt = select(t.bookings).where(t.bookings.c.host_id == host_id).order_by(t.bookings.c.id)
        return [Booking(**r) for r in self._all(stmt)]

    def get_by_id(self, booking_id: int) -> Booking | None:
        row = self._one(select(t.bookings).where(t.bookings.c.id == booking_id))
        return Booking(**row) if row else None

    def create(self, booking: Booking) -> Booking:
        self._insert(booking.model_dump())
        return booking

    def update_status(self, booking_id: int, status: str) -> Booking | None:
        return self.get_by_id(booking_id) if self._update(booking_id, {"status": status}) else None


class PostgresReviewRepository(_Base):
    table = t.reviews

    def get_by_property_id(self, property_id: int) -> list[Review]:
        stmt = select(t.reviews).where(t.reviews.c.property_id == property_id).order_by(t.reviews.c.id)
        return [Review(**r) for r in self._all(stmt)]

    def get_by_property_ids(self, property_ids: list[int]) -> list[Review]:
        if not property_ids:
            return []
        stmt = select(t.reviews).where(t.reviews.c.property_id.in_(property_ids)).order_by(t.reviews.c.id)
        return [Review(**r) for r in self._all(stmt)]

    def create(self, review: Review) -> Review:
        self._insert(review.model_dump())
        return review


class PostgresNotificationRepository(_Base):
    table = t.notifications

    def get_by_user_id(self, user_id: int) -> list[Notification]:
        stmt = select(t.notifications).where(t.notifications.c.user_id == user_id).order_by(t.notifications.c.id)
        return [Notification(**r) for r in self._all(stmt)]

    def mark_read(self, notification_id: int) -> Notification | None:
        if not self._update(notification_id, {"read": True}):
            return None
        row = self._one(select(t.notifications).where(t.notifications.c.id == notification_id))
        return Notification(**row) if row else None


    def create(self, notification: Notification) -> Notification:
        self._insert(notification.model_dump())
        return notification


class PostgresConversationRepository(_Base):
    table = t.conversations

    def _hydrate(self, rows: list[dict]) -> list[Conversation]:
        if not rows:
            return []
        ids = [r["id"] for r in rows]
        msgs = self._all(
            select(t.messages).where(t.messages.c.conversation_id.in_(ids)).order_by(t.messages.c.id)
        )
        by_conv: dict[int, list[Message]] = {i: [] for i in ids}
        for m in msgs:
            by_conv[m["conversation_id"]].append(
                Message(id=m["id"], sender_id=m["sender_id"], text=m["text"], created_at=m["created_at"])
            )
        return [Conversation(messages=by_conv[r["id"]], **r) for r in rows]

    def get_all(self) -> list[Conversation]:
        return self._hydrate(self._all(select(t.conversations).order_by(t.conversations.c.id)))

    def get_by_user_id(self, user_id: int) -> list[Conversation]:
        # `participants` es JSON: el filtro se hace en Python (portable entre motores).
        rows = [r for r in self._all(select(t.conversations).order_by(t.conversations.c.id))
                if user_id in r["participants"]]
        return self._hydrate(rows)

    def get_by_id(self, conversation_id: int) -> Conversation | None:
        row = self._one(select(t.conversations).where(t.conversations.c.id == conversation_id))
        return self._hydrate([row])[0] if row else None

    def add_message(self, conversation_id: int, message: Message) -> Conversation | None:
        with self.engine.begin() as c:
            if not c.execute(
                t.conversations.update().where(t.conversations.c.id == conversation_id)
                .values(last_message_at=message.created_at)
            ).rowcount:
                return None
            c.execute(t.messages.insert().values(conversation_id=conversation_id, **message.model_dump()))
        return self.get_by_id(conversation_id)

    def next_message_id(self) -> int:
        with self.engine.connect() as c:
            return (c.scalar(select(func.max(t.messages.c.id))) or 0) + 1

    def create(self, conversation: Conversation) -> Conversation:
        with self.engine.begin() as c:
            c.execute(t.conversations.insert().values(
                id=conversation.id, participants=conversation.participants,
                property_id=conversation.property_id, last_message_at=conversation.last_message_at,
            ))
            for m in conversation.messages:
                c.execute(t.messages.insert().values(conversation_id=conversation.id, **m.model_dump()))
        return conversation


class PostgresAmenityRepository(_Base):
    table = t.amenity_categories

    def get_all_categories(self) -> list[AmenityCategory]:
        cats = self._all(select(t.amenity_categories).order_by(t.amenity_categories.c.position))
        items = self._all(select(t.amenities).order_by(t.amenities.c.category_position, t.amenities.c.position))
        return [
            AmenityCategory(
                title=cat["title"],
                amenities=[
                    Amenity(id=a["id"], name=a["name"], icon=a["icon"])
                    for a in items if a["category_position"] == cat["position"]
                ],
            )
            for cat in cats
        ]


class PostgresConnectionRequestRepository(_Base):
    table = t.connection_requests

    def create(self, req: ConnectionRequest) -> ConnectionRequest:
        self._insert(req.model_dump())
        return req

    def get_by_id(self, req_id: int) -> ConnectionRequest | None:
        row = self._one(select(t.connection_requests).where(t.connection_requests.c.id == req_id))
        return ConnectionRequest(**row) if row else None

    def get_incoming(self, user_id: int) -> list[ConnectionRequest]:
        stmt = select(t.connection_requests).where(t.connection_requests.c.to_id == user_id).order_by(t.connection_requests.c.id)
        return [ConnectionRequest(**r) for r in self._all(stmt)]

    def set_status(self, req_id: int, status: str) -> ConnectionRequest | None:
        return self.get_by_id(req_id) if self._update(req_id, {"status": status}) else None


class PostgresFavoriteRepository(_Base):
    table = t.favorites

    def get_ids(self, user_id: int) -> list[int]:
        stmt = (select(t.favorites.c.property_id).where(t.favorites.c.user_id == user_id)
                .order_by(t.favorites.c.created_at, t.favorites.c.property_id))
        return [r["property_id"] for r in self._all(stmt)]

    def add(self, user_id: int, property_id: int) -> None:
        try:
            self._insert({"user_id": user_id, "property_id": property_id,
                          "created_at": datetime.now().isoformat(timespec="microseconds")})
        except IntegrityError:
            pass  # ya era favorita: la operación es idempotente

    def remove(self, user_id: int, property_id: int) -> None:
        with self.engine.begin() as c:
            c.execute(t.favorites.delete().where(
                (t.favorites.c.user_id == user_id) & (t.favorites.c.property_id == property_id)))


class PostgresVerificationRepository(_Base):
    table = t.verifications

    def create(self, verification: Verification) -> Verification:
        self._insert(verification.model_dump())
        return verification

    def get_by_id(self, verification_id: int) -> Verification | None:
        row = self._one(select(t.verifications).where(t.verifications.c.id == verification_id))
        return Verification(**row) if row else None

    def get_by_user_id(self, user_id: int) -> list[Verification]:
        stmt = select(t.verifications).where(t.verifications.c.user_id == user_id).order_by(t.verifications.c.id)
        return [Verification(**r) for r in self._all(stmt)]

    def get_by_status(self, status: str | None) -> list[Verification]:
        stmt = select(t.verifications).order_by(t.verifications.c.created_at, t.verifications.c.id)
        if status is not None:
            stmt = stmt.where(t.verifications.c.status == status)
        return [Verification(**r) for r in self._all(stmt)]

    def has_approved(self, user_id: int) -> bool:
        stmt = select(t.verifications.c.id).where(
            (t.verifications.c.user_id == user_id) & (t.verifications.c.status == "approved")).limit(1)
        return self._one(stmt) is not None

    def set_decision(self, verification_id: int, status: str, review_note: str | None, reviewed_at: str) -> Verification | None:
        ok = self._update(verification_id, {"status": status, "review_note": review_note, "reviewed_at": reviewed_at})
        return self.get_by_id(verification_id) if ok else None


class PostgresReportRepository(_Base):
    table = t.property_reports

    def create(self, report: PropertyReport) -> PropertyReport:
        self._insert(report.model_dump())
        return report

    def get_all(self) -> list[PropertyReport]:
        stmt = select(t.property_reports).order_by(t.property_reports.c.created_at, t.property_reports.c.id)
        return [PropertyReport(**r) for r in self._all(stmt)]

    def get_by_property_id(self, property_id: int) -> list[PropertyReport]:
        stmt = (
            select(t.property_reports)
            .where(t.property_reports.c.property_id == property_id)
            .order_by(t.property_reports.c.id)
        )
        return [PropertyReport(**r) for r in self._all(stmt)]

    def has_reported(self, property_id: int, user_id: int) -> bool:
        stmt = select(t.property_reports.c.id).where(
            (t.property_reports.c.property_id == property_id) & (t.property_reports.c.reporter_id == user_id)
        ).limit(1)
        return self._one(stmt) is not None
