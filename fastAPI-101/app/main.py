"""
FastAPI application factory.
Run with: uvicorn main:app --reload
"""

import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_redoc_html
from fastapi.responses import HTMLResponse, JSONResponse
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.exceptions import (
    CategoryInUseError,
    CategoryNameExistsError,
    CategoryNotFoundError,
    ItemNotFoundError,
    UserEmailExistsError,
)
from app.rate_limit import limiter
from app.routers import auth, categories, health, items

logger = logging.getLogger("app")


def configure_logging() -> None:
    """Configure application logging from settings."""
    settings = get_settings()
    log_level = getattr(
        logging,
        settings.log_level.upper(),
        logging.INFO,
    )
    log_format = "%(asctime)s %(levelname)s [%(name)s] %(message)s"

    app_logger = logging.getLogger("app")
    app_logger.disabled = False
    app_logger.setLevel(log_level)
    app_logger.propagate = False

    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(log_format))
        app_logger.addHandler(handler)


def run_migrations() -> None:
    """Apply pending Alembic migrations."""
    from alembic import command
    from alembic.config import Config

    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    settings = get_settings()

    if not settings.stateless_mode:
        run_migrations()

    configure_logging()
    logger.info("Starting application")

    yield

    logger.info("Shutting down application")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    application = FastAPI(
        title="Azure Self-Healing Application",
        description="FastAPI application for Azure self-healing demonstration",
        version="1.0.0",
        lifespan=lifespan,
        redoc_url=None,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.state.limiter = limiter

    @application.exception_handler(RateLimitExceeded)
    async def rate_limit_handler(
        request: Request,
        exc: RateLimitExceeded,
    ):
        return JSONResponse(
            status_code=429,
            content={
                "detail": "Rate limit exceeded",
                "code": "RATE_LIMIT_EXCEEDED",
            },
        )

    @application.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        log = logger.warning if response.status_code >= 400 else logger.info

        log(
            "%s %s %s %.1fms",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response

    @application.exception_handler(ItemNotFoundError)
    async def item_not_found_handler(
        request: Request,
        exc: ItemNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={
                "detail": "Item not found",
                "code": "ITEM_NOT_FOUND",
            },
        )

    @application.exception_handler(CategoryNotFoundError)
    async def category_not_found_handler(
        request: Request,
        exc: CategoryNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={
                "detail": "Category not found",
                "code": "CATEGORY_NOT_FOUND",
            },
        )

    @application.exception_handler(CategoryInUseError)
    async def category_in_use_handler(
        request: Request,
        exc: CategoryInUseError,
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": "Category has items and cannot be deleted",
                "code": "CATEGORY_IN_USE",
            },
        )

    @application.exception_handler(CategoryNameExistsError)
    async def category_name_exists_handler(
        request: Request,
        exc: CategoryNameExistsError,
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": f"Category name '{exc.name}' already exists",
                "code": "CATEGORY_NAME_EXISTS",
            },
        )

    @application.exception_handler(UserEmailExistsError)
    async def user_email_exists_handler(
        request: Request,
        exc: UserEmailExistsError,
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": "User email already registered",
                "code": "USER_EMAIL_EXISTS",
            },
        )

    @application.exception_handler(SQLAlchemyError)
    async def database_error_handler(
        request: Request,
        exc: SQLAlchemyError,
    ):
        logger.exception(
            "Database error on %s %s",
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Database error",
                "code": "DB_ERROR",
            },
        )

    # Stateless mode: register only database-independent endpoints.
    if settings.stateless_mode:

        @application.get("/live")
        def liveness():
            """Liveness endpoint for Azure Container Apps."""

            simulate_failure = os.getenv("SIMULATE_LIVENESS_FAILURE", "false").lower() == "true"

            if simulate_failure:
                return Response(
                    content='{"status":"unhealthy"}',
                    status_code=500,
                    media_type="application/json",
                )

            return {"status": "alive"}

        @application.get("/health")
        def readiness():
            """Database-independent readiness endpoint."""
            return {"status": "ok"}

    else:
        # Original database-backed application functionality.
        application.include_router(health.router)
        application.include_router(auth.router)
        application.include_router(categories.router)
        application.include_router(items.router)

    @application.get("/redoc", include_in_schema=False)
    async def redoc_html() -> HTMLResponse:
        return get_redoc_html(
            openapi_url=application.openapi_url,
            title=f"{application.title} - ReDoc",
            redoc_js_url=(
                "https://cdn.jsdelivr.net/npm/" "redoc@2.1.5/bundles/redoc.standalone.js"
            ),
        )

    return application


app = create_app()
