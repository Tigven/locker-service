# Locker Provider Service

Internal service behind our locker network. It owns locations and compartments and
exposes them to partner integrations.

Partners are delivery companies that dispatch parcels to our lockers. Each physical
compartment belongs to a location and has a fixed size.

## Stack

Python 3.12, FastAPI, asyncpg, PostgreSQL 17.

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
