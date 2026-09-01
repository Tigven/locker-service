from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class CompartmentSize(StrEnum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


@dataclass(frozen=True, slots=True)
class Compartment:
    id: UUID
    location_id: UUID
    size: CompartmentSize


@dataclass(frozen=True, slots=True)
class Reservation:
    id: UUID
    partner_order_id: str
    compartment_id: UUID
    expires_at: datetime
    courier_code: str
