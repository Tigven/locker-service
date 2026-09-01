from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from app.domain import Compartment, CompartmentSize, Reservation
from app.service import NoCompartmentAvailable, ReservationService


@dataclass
class FakeReservationRepository:
    compartment: Compartment | None
    reservations_by_order: dict[str, Reservation] = field(default_factory=dict)
    created: list[Reservation] = field(default_factory=list)
    reserved_compartments: list[UUID] = field(default_factory=list)

    async def find_by_order(self, partner_order_id: str) -> Reservation | None:
        return self.reservations_by_order.get(partner_order_id)

    async def find_available(
        self,
        location_id: UUID,
        size: CompartmentSize,
    ) -> Compartment | None:
        if (
            self.compartment is None
            or self.compartment.location_id != location_id
            or self.compartment.size != size
        ):
            return None
        return self.compartment

    async def create_reservation(
        self,
        *,
        partner_order_id: str,
        compartment_id: UUID,
        expires_at: datetime,
        courier_code: str,
    ) -> Reservation:
        reservation = Reservation(
            id=uuid4(),
            partner_order_id=partner_order_id,
            compartment_id=compartment_id,
            expires_at=expires_at,
            courier_code=courier_code,
        )
        self.created.append(reservation)
        self.reservations_by_order[partner_order_id] = reservation
        return reservation

    async def mark_reserved(self, compartment_id: UUID) -> None:
        self.reserved_compartments.append(compartment_id)


@pytest.fixture
def location_id() -> UUID:
    return uuid4()


@pytest.fixture
def compartment(location_id: UUID) -> Compartment:
    return Compartment(
        id=uuid4(),
        location_id=location_id,
        size=CompartmentSize.MEDIUM,
    )


def build_service(
    repository: FakeReservationRepository,
    *,
    code_generator: Callable[[], str] = lambda: "482917",
) -> ReservationService:
    return ReservationService(
        repository,
        clock=lambda: datetime(2026, 8, 30, 18, 0, tzinfo=UTC),
        code_generator=code_generator,
    )


async def test_creates_reservation_for_available_compartment(
    location_id: UUID,
    compartment: Compartment,
) -> None:
    repository = FakeReservationRepository(compartment=compartment)
    service = build_service(repository)

    reservation = await service.reserve(
        partner_order_id="order-123",
        location_id=location_id,
        package_size=CompartmentSize.MEDIUM,
    )

    assert reservation.partner_order_id == "order-123"
    assert reservation.compartment_id == compartment.id
    assert reservation.expires_at == datetime(2026, 8, 31, 6, 0, tzinfo=UTC)
    assert reservation.courier_code == "482917"
    assert repository.reserved_compartments == [compartment.id]


async def test_repeated_request_returns_existing_reservation(
    location_id: UUID,
    compartment: Compartment,
) -> None:
    repository = FakeReservationRepository(compartment=compartment)
    service = build_service(repository)

    first = await service.reserve(
        partner_order_id="order-123",
        location_id=location_id,
        package_size=CompartmentSize.MEDIUM,
    )
    second = await service.reserve(
        partner_order_id="order-123",
        location_id=location_id,
        package_size=CompartmentSize.MEDIUM,
    )

    assert second == first
    assert len(repository.created) == 1


async def test_rejects_request_when_no_compartment_is_available(location_id: UUID) -> None:
    repository = FakeReservationRepository(compartment=None)
    service = build_service(repository)

    with pytest.raises(NoCompartmentAvailable):
        await service.reserve(
            partner_order_id="order-123",
            location_id=location_id,
            package_size=CompartmentSize.MEDIUM,
        )

    assert repository.created == []
