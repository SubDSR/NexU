"""Esquema SQL (SQLAlchemy Core). Portable: PostgreSQL en producción, SQLite en tests."""
from __future__ import annotations
from sqlalchemy import (
    JSON, Boolean, Column, Float, ForeignKey, Index, Integer, MetaData, String, Table, Text,
)
from sqlalchemy.dialects.postgresql import JSONB

metadata = MetaData()

# JSONB en PostgreSQL, JSON genérico en el resto de motores.
Json = JSON().with_variant(JSONB(), "postgresql")


def _pk() -> Column:
    # IDs asignados por la capa de servicio (next_id), no por la BD.
    return Column("id", Integer, primary_key=True, autoincrement=False)


users = Table(
    "users", metadata, _pk(),
    Column("email", String(255), nullable=False, unique=True),
    Column("hashed_password", String(255), nullable=False),
    Column("first_name", String(100), nullable=False),
    Column("last_name", String(100), nullable=False),
    Column("role", String(20), nullable=False),
    Column("avatar_url", Text, nullable=False, default=""),
    Column("phone", String(40), nullable=False, default=""),
    Column("bio", Text, nullable=False, default=""),
    Column("created_at", String(10), nullable=False),
    Column("lifestyle_preferences", Json, nullable=True),
)

properties = Table(
    "properties", metadata, _pk(),
    Column("host_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("title", String(255), nullable=False),
    Column("description", Text, nullable=False),
    Column("short_description", Text, nullable=False),
    Column("room_type", String(20), nullable=False),
    Column("price_per_month", Float, nullable=False),
    Column("price_per_night", Float, nullable=False, default=0.0),
    Column("currency", String(3), nullable=False, default="PEN"),
    Column("location", String(255), nullable=False),
    Column("district", String(100), nullable=False, index=True),
    Column("city", String(100), nullable=False),
    Column("country", String(100), nullable=False),
    Column("lat", Float, nullable=False),
    Column("lng", Float, nullable=False),
    Column("images", Json, nullable=False),
    Column("amenities", Json, nullable=False),
    Column("capacity", Integer, nullable=False),
    Column("bedrooms", Integer, nullable=False),
    Column("beds", Integer, nullable=False),
    Column("bathrooms", Integer, nullable=False),
    Column("checkin_time", String(5), nullable=False),
    Column("checkout_time", String(5), nullable=False),
    Column("house_rules", Json, nullable=False),
    Column("status", String(20), nullable=False, index=True),
    Column("availability_status", String(20), nullable=False),
    Column("verified_host", Boolean, nullable=False),
    Column("nearest_university", String(100), nullable=False, index=True),
    Column("distance_to_university_minutes", Integer, nullable=False),
    Column("created_at", String(10), nullable=False),
)

bookings = Table(
    "bookings", metadata, _pk(),
    Column("property_id", Integer, ForeignKey("properties.id"), nullable=False),
    Column("tenant_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("host_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("start_month", String(7), nullable=False),
    Column("duration_months", Integer, nullable=False),
    Column("resident_count", Integer, nullable=False),
    Column("price_per_month", Float, nullable=False),
    Column("service_fee", Float, nullable=False),
    Column("total_amount", Float, nullable=False),
    Column("currency", String(3), nullable=False, default="PEN"),
    Column("status", String(20), nullable=False),
    Column("guest_message", Text, nullable=True),
    Column("host_note", Text, nullable=True),
    Column("created_at", String(10), nullable=False),
)

reviews = Table(
    "reviews", metadata, _pk(),
    Column("property_id", Integer, ForeignKey("properties.id"), nullable=False, index=True),
    Column("booking_id", Integer, nullable=False),
    Column("reviewer_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("rating", Integer, nullable=False),
    Column("comment", Text, nullable=False),
    Column("created_at", String(10), nullable=False),
)

notifications = Table(
    "notifications", metadata, _pk(),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("type", String(40), nullable=False),
    Column("title", String(255), nullable=False),
    Column("message", Text, nullable=False),
    Column("read", Boolean, nullable=False, default=False),
    Column("created_at", String(19), nullable=False),
)

conversations = Table(
    "conversations", metadata, _pk(),
    Column("participants", Json, nullable=False),
    Column("property_id", Integer, nullable=True),
    Column("last_message_at", String(40), nullable=False),
)

messages = Table(
    "messages", metadata, _pk(),
    Column("conversation_id", Integer, ForeignKey("conversations.id"), nullable=False),
    Column("sender_id", Integer, nullable=False),
    Column("text", Text, nullable=False),
    Column("created_at", String(40), nullable=False),
    Index("ix_messages_conversation", "conversation_id"),
)

connection_requests = Table(
    "connection_requests", metadata, _pk(),
    Column("from_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("to_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("status", String(20), nullable=False),
    Column("created_at", String(40), nullable=False),
)

amenity_categories = Table(
    "amenity_categories", metadata,
    Column("position", Integer, primary_key=True, autoincrement=False),
    Column("title", String(100), nullable=False),
)

amenities = Table(
    "amenities", metadata,
    Column("id", String(40), primary_key=True),
    Column("category_position", Integer, ForeignKey("amenity_categories.position"), nullable=False),
    Column("position", Integer, nullable=False),
    Column("name", String(100), nullable=False),
    Column("icon", String(40), nullable=False),
)

favorites = Table(
    "favorites", metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True, autoincrement=False),
    Column("property_id", Integer, ForeignKey("properties.id"), primary_key=True, autoincrement=False),
    Column("created_at", String(40), nullable=False),
)

verifications = Table(
    "verifications", metadata, _pk(),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("property_id", Integer, ForeignKey("properties.id"), nullable=False),
    Column("dni", String(8), nullable=False),
    Column("evidence_url", String(500), nullable=True),
    Column("notes", String(500), nullable=True),
    Column("status", String(20), nullable=False, index=True),
    Column("review_note", String(500), nullable=True),
    Column("created_at", String(40), nullable=False),
    Column("reviewed_at", String(40), nullable=True),
)

property_reports = Table(
    "property_reports", metadata, _pk(),
    Column("property_id", Integer, ForeignKey("properties.id"), nullable=False, index=True),
    Column("reporter_id", Integer, ForeignKey("users.id"), nullable=False, index=True),
    Column("reason", String(120), nullable=False),
    Column("details", String(500), nullable=True),
    Column("status", String(20), nullable=False, index=True),
    Column("created_at", String(40), nullable=False),
)
