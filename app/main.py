from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import healt_router
from app.api.v1.router import v1_api_router
from app.core.config import Settings, get_settings
from app.core.logging import setup_logging
from app.db.session import create_db_engine, create_session_factory
from app.handlers.errors.error_handlers import register_error_handlers

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    logger = setup_logging(str(settings.log_level))

    try:
        async with AsyncExitStack() as stack:
            write_engine = create_db_engine(str(settings.database_url))
            stack.push_async_callback(write_engine.dispose)

            app.state.write_engine = write_engine

            app.state.write_session_factory = create_session_factory(write_engine)

            logger.info("API Startup")
            yield
    finally:
        logger.info("API Shutdown")


def _register_middleware(app: FastAPI, settings: Settings) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _register_routers(app: FastAPI, settings: Settings) -> None:
    app.include_router(healt_router)
    app.include_router(v1_api_router, prefix=settings.api_v1_prefix)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
        debug=settings.is_deguging_on,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
    )

    _register_middleware(app, settings)
    _register_routers(app, settings)
    register_error_handlers(app)

    return app


app = create_app()
