from time import perf_counter

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis import Redis
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from sqlalchemy import text

from app.api.deps import limiter
from app.api.routers import auth, checkins, dashboard, questions, recommendations, settings
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.db.session import SessionLocal

settings_obj = get_settings()
configure_logging(settings_obj.log_level)
logger = get_logger(app="drishti")

app = FastAPI(title=settings_obj.app_name, version="1.0.0")
app.state.limiter = limiter

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings_obj.cors_origin_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SlowAPIMiddleware)


@app.middleware("http")
async def request_context_logging(request: Request, call_next):
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = round((perf_counter() - started) * 1000, 2)
        logger.exception(
            "request_failed",
            method=request.method,
            path=request.url.path,
            client=get_remote_address(request),
            duration_ms=duration_ms,
        )
        raise
    duration_ms = round((perf_counter() - started) * 1000, 2)
    logger.info(
        "request_complete",
        method=request.method,
        path=request.url.path,
        client=get_remote_address(request),
        duration_ms=duration_ms,
        status_code=response.status_code,
    )
    return response


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": "Rate limit exceeded"},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("validation_error", path=request.url.path, errors=exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("unhandled_exception", path=request.url.path, error=str(exc))
    if settings_obj.env == "production":
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready")
def readiness() -> JSONResponse:
    readiness_payload = {"database": False, "redis": False}

    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        readiness_payload["database"] = True
    except Exception as exc:  # noqa: BLE001
        logger.warning("database_not_ready", error=str(exc))

    try:
        redis_client = Redis.from_url(settings_obj.redis_url, socket_timeout=1)
        readiness_payload["redis"] = bool(redis_client.ping())
    except Exception as exc:  # noqa: BLE001
        logger.warning("redis_not_ready", error=str(exc))

    is_ready = readiness_payload["database"] and (
        readiness_payload["redis"] or not settings_obj.redis_required_for_readiness
    )
    return JSONResponse(
        status_code=200 if is_ready else 503,
        content={"status": "ready" if is_ready else "not_ready", "checks": readiness_payload},
    )


app.include_router(auth.router, prefix=settings_obj.api_v1_prefix)
app.include_router(questions.router, prefix=settings_obj.api_v1_prefix)
app.include_router(checkins.router, prefix=settings_obj.api_v1_prefix)
app.include_router(recommendations.router, prefix=settings_obj.api_v1_prefix)
app.include_router(dashboard.router, prefix=settings_obj.api_v1_prefix)
app.include_router(settings.router, prefix=settings_obj.api_v1_prefix)
