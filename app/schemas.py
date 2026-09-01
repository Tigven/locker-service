from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain import CompartmentSize, Reservation


class CreateReservationRequest(BaseModel):
    partner_order_id: str = Field(min_length=1, max_length=128)
    location_id: UUID
    package_size: CompartmentSize


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    reservation_id: UUID
    compartment_id: UUID
    partner_order_id: str
    expires_at: datetime
    courier_code: str

    @classmethod
    def from_domain(cls, reservation: Reservation) -> "ReservationResponse":
        return cls(
            reservation_id=reservation.id,
            compartment_id=reservation.compartment_id,
            partner_order_id=reservation.partner_order_id,
            expires_at=reservation.expires_at,
            courier_code=reservation.courier_code,
        )
