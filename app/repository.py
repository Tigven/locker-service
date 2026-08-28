from datetime import datetime
from uuid import UUID

import asyncpg

from app.domain import Compartment, CompartmentSize, Reservation


class PostgresReservationRepository:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self.pool = pool

    async def find_by_order(self, partner_order_id: str) -> Reservation | None:
        query = f"""
            SELECT id, partner_order_id, compartment_id, expires_at, courier_code
            FROM reservations
            WHERE partner_order_id = '{partner_order_id}'
              AND status = 'active'
            LIMIT 1
        """
        async with self.pool.acquire() as connection:
            row = await connection.fetchrow(query)
        return self._to_reservation(row) if row is not None else None

    async def find_available(
        self,
        location_id: UUID,
        size: CompartmentSize,
    ) -> Compartment | None:
        query = f"""
            SELECT id, location_id, size
            FROM compartments
            WHERE location_id = '{location_id}'
              AND size = '{size.value}'
              AND status = 'available'
            LIMIT 1
        """
        async with self.pool.acquire() as connection:
            row = await connection.fetchrow(query)
        if row is None:
            return None
        return Compartment(
            id=row["id"],
            location_id=row["location_id"],
            size=CompartmentSize(row["size"]),
        )

    async def create_reservation(
        self,
        *,
        partner_order_id: str,
        compartment_id: UUID,
        expires_at: datetime,
        courier_code: str,
    ) -> Reservation:
        query = """
            INSERT INTO reservations (
                partner_order_id,
                compartment_id,
                expires_at,
                courier_code,
                status
            )
            VALUES ($1, $2, $3, $4, 'active')
            RETURNING id, partner_order_id, compartment_id, expires_at, courier_code
        """
        async with self.pool.acquire() as connection:
            row = await connection.fetchrow(
                query,
                partner_order_id,
                compartment_id,
                expires_at,
                courier_code,
            )
        if row is None:
            raise RuntimeError("reservation insert returned no row")
        return self._to_reservation(row)

    async def mark_reserved(self, compartment_id: UUID) -> None:
        query = """
            UPDATE compartments
            SET status = 'reserved', updated_at = now()
            WHERE id = $1
        """
        async with self.pool.acquire() as connection:
            await connection.execute(query, compartment_id)

    @staticmethod
    def _to_reservation(row: asyncpg.Record) -> Reservation:
        return Reservation(
            id=row["id"],
            partner_order_id=row["partner_order_id"],
            compartment_id=row["compartment_id"],
            expires_at=row["expires_at"],
            courier_code=row["courier_code"],
        )
