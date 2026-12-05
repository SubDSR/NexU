from __future__ import annotations
from contextlib import asynccontextmanager
from typing import AsyncIterator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.v1.router import router
from app.repositories.memory import (
    MemoryUserRepository,
    MemoryPropertyRepository,
    MemoryBookingRepository,
    MemoryReviewRepository,
    MemoryNotificationRepository,
    MemoryConversationRepository,
    MemoryAmenityRepository,
    MemoryConnectionRequestRepository,
    MemoryFavoriteRepository,
    MemoryVerificationRepository,
    MemoryReportRepository,
)
from app.services.storage import MemoryStorageRepository
from app.services.admin_bootstrap import ensure_admin
from mock_data import (
    USERS, PROPERTIES, BOOKINGS, REVIEWS,
    NOTIFICATIONS, CONVERSATIONS, AMENITY_CATEGORIES,
)


def _init_memory_repos(app: FastAPI) -> None:
    app.state.user_repo = MemoryUserRepository(USERS)
    app.state.property_repo = MemoryPropertyRepository(PROPERTIES)
    app.state.booking_repo = MemoryBookingRepository(BOOKINGS)
    app.state.review_repo = MemoryReviewRepository(REVIEWS)
    app.state.notification_repo = MemoryNotificationRepository(NOTIFICATIONS)
    app.state.conversation_repo = MemoryConversationRepository(CONVERSATIONS)
    app.state.amenity_repo = MemoryAmenityRepository(AMENITY_CATEGORIES)
    app.state.connection_request_repo = MemoryConnectionRequestRepository([])
    app.state.favorite_repo = MemoryFavoriteRepository()
    app.state.verification_repo = MemoryVerificationRepository()
    app.state.report_repo = MemoryReportRepository()


def _init_sql_repos(app: FastAPI, url: str) -> None:
    from app.db import make_engine, init_db, seed_if_empty, sync_amenity_catalog
    from app.repositories import postgres as pg

    engine = make_engine(url)
    init_db(engine)
    if settings.db_seed:
        seed_if_empty(engine)
    sync_amenity_catalog(engine)
    app.state.db_engine = engine
    app.state.user_repo = pg.PostgresUserRepository(engine)
    app.state.property_repo = pg.PostgresPropertyRepository(engine)
    app.state.booking_repo = pg.PostgresBookingRepository(engine)
    app.state.review_repo = pg.PostgresReviewRepository(engine)
    app.state.notification_repo = pg.PostgresNotificationRepository(engine)
    app.state.conversation_repo = pg.PostgresConversationRepository(engine)
    app.state.amenity_repo = pg.PostgresAmenityRepository(engine)
    app.state.connection_request_repo = pg.PostgresConnectionRequestRepository(engine)
    app.state.favorite_repo = pg.PostgresFavoriteRepository(engine)
    app.state.verification_repo = pg.PostgresVerificationRepository(engine)
    app.state.report_repo = pg.PostgresReportRepository(engine)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    if settings.database_url:
        _init_sql_repos(app, settings.database_url)
    else:
        _init_memory_repos(app)
    app.state.storage_repo = MemoryStorageRepository()
    ensure_admin(app.state.user_repo, settings.admin_email, settings.admin_password)
    yield
    engine = getattr(app.state, "db_engine", None)
    if engine is not None:
        engine.dispose()


app = FastAPI(
    title="NexU API",
    description="Backend para la plataforma de alquiler universitario NexU — Lima, Perú",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept", "Origin", "X-Requested-With"],
)

app.include_router(router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": "1.0.0"}
