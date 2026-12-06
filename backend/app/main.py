"""FastAPI application entrypoint, middleware, and health checks."""

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import from_url as redis_from_url
from sqlalchemy import text

from app.core.config import get_settings
from app.core.logging import configure_logging, correlation_id_var, get_logger
from app.db.session import engine

settings = get_settings()
configure_logging(log_level=settings.LOG_LEVEL, environment=settings.ENVIRONMENT)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("startup", app=settings.APP_NAME, environment=settings.ENVIRONMENT)
    yield
    await engine.dispose()
    logger.info("shutdown", app=settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="Intelligent Restaurant Management & Bilingual Voice Agent API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next) -> Response:
    """Attach a unique correlation_id to every request for tracing & audit logs."""
    cid = request.headers.get("X-Correlation-ID") or f"req_{uuid.uuid4().hex[:12]}"
    token = correlation_id_var.set(cid)
    try:
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = cid
        return response
    finally:
        correlation_id_var.reset(token)


async def _check_health() -> dict[str, str]:
    db_status = "unavailable"
    redis_status = "unavailable"

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as exc:
        logger.warning("healthcheck_db_failed", error=str(exc))

    try:
        redis_client = redis_from_url(settings.REDIS_URL, socket_connect_timeout=1.5)
        await redis_client.ping()
        await redis_client.aclose()
        redis_status = "ok"
    except Exception as exc:
        logger.warning("healthcheck_redis_failed", error=str(exc))

    overall = "ok" if db_status == "ok" and redis_status == "ok" else "degraded"
    return {
        "status": overall,
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "redis": redis_status,
    }


@app.get("/health", tags=["Health"])
async def health_root() -> dict[str, str]:
    return await _check_health()


@app.get(f"{settings.API_V1_PREFIX}/health", tags=["Health"])
async def health_v1() -> dict[str, str]:
    return await _check_health()
