from dataclasses import dataclass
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
