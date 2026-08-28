import logging
import random
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Protocol
from uuid import UUID

from app.domain import Compartment, CompartmentSize, Reservation

logger = logging.getLogger(__name__)

RESERVATION_TTL = timedelta(hours=12)


class NoCompartmentAvailable(Exception):
    pass


class ReservationRepository(Protocol):
    async def find_by_order(self, partner_order_id: str) -> Reservation | None: ...

    async def find_available(
        self,
        location_id: UUID,
        size: CompartmentSize,
    ) -> Compartment | None: ...

    async def create_reservation(
        self,
        *,
        partner_order_id: str,
        compartment_id: UUID,
        expires_at: datetime,
        courier_code: str,
    ) -> Reservation: ...

    async def mark_reserved(self, compartment_id: UUID) -> None: ...


def generate_courier_code() -> str:
    return str(random.randint(100000, 999999))


class ReservationService:
    def __init__(
        self,
        repository: ReservationRepository,
        *,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
        code_generator: Callable[[], str] = generate_courier_code,
    ) -> None:
        self.repository = repository
        self.clock = clock
        self.code_generator = code_generator

    async def reserve(
        self,
        *,
        partner_order_id: str,
        location_id: UUID,
        package_size: CompartmentSize,
    ) -> Reservation:
        existing = await self.repository.find_by_order(partner_order_id)
        if existing is not None:
            return existing

        compartment = await self.repository.find_available(location_id, package_size)
        if compartment is None:
            raise NoCompartmentAvailable

        courier_code = self.code_generator()
        reservation = await self.repository.create_reservation(
            partner_order_id=partner_order_id,
            compartment_id=compartment.id,
            expires_at=self.clock() + RESERVATION_TTL,
            courier_code=courier_code,
        )

        await self.repository.mark_reserved(compartment.id)
        logger.info(
            "Created reservation %s with courier code %s",
            reservation.id,
            courier_code,
        )
        return reservation
