"""Unit tests for health endpoint and correlation_id middleware."""

from unittest.mock import AsyncMock, MagicMock, patch

from httpx import ASGITransport, AsyncClient

from app.main import app


async def test_health_returns_ok_when_dependencies_healthy() -> None:
    mock_conn = AsyncMock()
    mock_conn.execute = AsyncMock(return_value=None)
    mock_ctx = AsyncMock()
    mock_ctx.__aenter__.return_value = mock_conn
    mock_ctx.__aexit__.return_value = False

    mock_engine = MagicMock()
    mock_engine.connect.return_value = mock_ctx

    mock_redis = AsyncMock()
    mock_redis.ping = AsyncMock(return_value=True)
    mock_redis.aclose = AsyncMock(return_value=None)

    with (
        patch("app.main.engine", mock_engine),
        patch("app.main.redis_from_url", return_value=mock_redis),
    ):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get(
                "/api/v1/health", headers={"X-Correlation-ID": "req_test_123"}
            )

    assert resp.status_code == 200
    assert resp.headers["X-Correlation-ID"] == "req_test_123"
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["redis"] == "ok"


async def test_health_degraded_when_services_unreachable() -> None:
    mock_engine = MagicMock()
    mock_engine.connect.side_effect = ConnectionError("db down")

    with (
        patch("app.main.engine", mock_engine),
        patch("app.main.redis_from_url", side_effect=ConnectionError("redis down")),
    ):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/health")

    assert resp.status_code == 200
    assert resp.headers["X-Correlation-ID"].startswith("req_")
    body = resp.json()
    assert body["status"] == "degraded"
    assert body["database"] == "unavailable"
    assert body["redis"] == "unavailable"
