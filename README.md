# Locker Provider Service

Internal service behind our locker network. It owns locations and compartments and
exposes them to partner integrations.

Partners are delivery companies that dispatch parcels to our lockers. Each physical
compartment belongs to a location and has a fixed size.

## Stack

Python 3.12, FastAPI, asyncpg, PostgreSQL 17.

## Reservations

Partners are delivery companies. When a parcel is labelled and sorted onto a delivery
route at the partner's depot — usually the evening before the run — their system
reserves a compartment at the destination locker through this endpoint.

The response names the compartment and returns a six-digit courier code. Both travel
with the parcel: the courier's app shows which door to use and the code opens it. If
no suitable compartment is available, the partner finds out at the depot, where
rerouting the parcel to another locker still costs nothing.

A reservation holds the compartment for 12 hours, which covers the delivery run.
`partner_order_id` is the partner's own identifier for the order being delivered.

```http
POST /v1/reservations
Content-Type: application/json

{
  "partner_order_id": "order-123",
  "location_id": "11111111-1111-1111-1111-111111111111",
  "package_size": "medium"
}
```

Successful response:

```json
{
  "reservation_id": "15c1e5ad-a74b-4dd0-b2df-8efcd835eafa",
  "compartment_id": "8b73d95a-985e-4ccc-9ed4-7d9c2150af82",
  "partner_order_id": "order-123",
  "expires_at": "2026-08-31T06:00:00Z",
  "courier_code": "482917"
}
```

If no suitable compartment is available, the endpoint returns HTTP 409.

## Running the project

Requirements: Python 3.12, `uv`, Docker, and Docker Compose.

```bash
make setup
make db-up
make test
make run
```

The API is then available at `http://localhost:8000`; interactive documentation is at
`http://localhost:8000/docs`.
