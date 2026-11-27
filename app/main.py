from contextlib import asynccontextmanager, AsyncExitStack
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings, Settings
from app.db.session import create_db_engine, create_session_factory
from app.api.health import healt_router
from app.api.v1.router import v1_api_router


@asynccontextmanager
async def lifespan(app: FastAPI ) -> AsyncGenerator[None]:
    settings = get_settings()

    async with AsyncExitStack() as stack:
        write_engine = create_db_engine(str(settings.database_url), echo=settings.is_deguging_on)
        stack.push_async_callback(write_engine.dispose)

        app.state.write_engine = write_engine

        app.state.write_session_factory = create_session_factory(write_engine)

        yield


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



def create_app()->FastAPI:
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
    _register_routers(app,settings)

    return app


app = create_app()