from app.main import health


async def test_health_reports_ok() -> None:
    assert await health() == {"status": "ok"}
