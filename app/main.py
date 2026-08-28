import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, HTTPException, Request, status

from app.repository import PostgresReservationRepository
from app.schemas import CreateReservationRequest, ReservationResponse
from app.service import NoCompartmentAvailable, ReservationService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    pool = await asyncpg.create_pool(
        os.getenv(
            "DATABASE_URL",
            "postgresql://locker:locker@localhost:5432/locker",
        ),
        min_size=1,
        max_size=10,
    )
    if pool is None:
        raise RuntimeError("could not create database pool")
    app.state.pool = pool
    app.state.reservation_service = ReservationService(
        PostgresReservationRepository(pool)
    )
    yield
    await pool.close()


app = FastAPI(title="Locker Provider API", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/v1/reservations",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_reservation(
    payload: CreateReservationRequest,
    request: Request,
) -> ReservationResponse:
    service: ReservationService = request.app.state.reservation_service
    try:
        reservation = await service.reserve(
            partner_order_id=payload.partner_order_id,
            location_id=payload.location_id,
            package_size=payload.package_size,
        )
    except NoCompartmentAvailable as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No suitable compartment is available",
        ) from error
    return ReservationResponse.from_domain(reservation)
