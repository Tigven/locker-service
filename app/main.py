import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI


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
    yield
    await pool.close()


app = FastAPI(title="Locker Provider API", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
