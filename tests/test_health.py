import asyncio
from collections.abc import AsyncIterator, Iterator
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import TextClause

from app.api.deps import get_db
from app.api.health import healt_router
from app.core.config import Settings, get_settings


@pytest.fixture
def health_client() -> Iterator[tuple[TestClient, AsyncMock]]:
    session = AsyncMock(spec=AsyncSession)

    async def override_db() -> AsyncIterator[AsyncSession]:
        yield session

    def override_settings() -> Settings:
        return Settings(
            _env_file=None,
            database_url="postgresql+psycopg://localhost/talentscan_test",
            jwt_secret="test-secret-that-is-at-least-32-characters-long",
            app_version="0.1.0",
            environment="local",
        )

    app = FastAPI()
    app.include_router(healt_router)
    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_settings] = override_settings

    with TestClient(app) as client:
        yield client, session


def test_health_returns_ok_when_postgresql_responds(
    health_client: tuple[TestClient, AsyncMock],
) -> None:
    client, session = health_client

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "version": "0.1.0",
        "environment": "local",
    }
    session.execute.assert_awaited_once()
    assert str(session.execute.await_args.args[0]) == "SELECT 1"


def test_health_returns_unavailable_when_connection_fails(
    health_client: tuple[TestClient, AsyncMock],
) -> None:
    client, session = health_client
    session.execute.side_effect = OperationalError(
        None, None, OSError("Connection refused")
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database unavailable",
        "code": "DATABASE_UNAVAILABLE",
    }


def test_health_returns_unavailable_when_query_times_out(
    health_client: tuple[TestClient, AsyncMock],
) -> None:
    client, session = health_client

    async def wait_for_database(_statement: TextClause) -> None:
        await asyncio.Event().wait()

    session.execute.side_effect = wait_for_database

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["code"] == "DATABASE_UNAVAILABLE"
