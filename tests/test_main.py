import asyncio
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import FastAPI


def test_lifespan_logs_shutdown_after_dispose_on_exception(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://localhost/test")
    monkeypatch.setenv("JWT_SECRET", "test-secret-that-is-at-least-32-characters-long")
    # The API imports the Celery app (to queue emails), which requires REDIS_URL.
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    from app import main

    events: list[str] = []
    engine = Mock()
    engine.dispose = AsyncMock(side_effect=lambda: events.append("dispose"))
    logger = Mock()
    logger.info.side_effect = events.append

    create_engine = Mock(return_value=engine)
    monkeypatch.setattr(main, "create_db_engine", create_engine)
    monkeypatch.setattr(main, "create_session_factory", Mock())
    monkeypatch.setattr(main, "setup_logging", Mock(return_value=logger))

    async def run_lifespan() -> None:
        async with main.lifespan(FastAPI()):
            raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        asyncio.run(run_lifespan())

    assert events == ["API Startup", "dispose", "API Shutdown"]
    assert "echo" not in create_engine.call_args.kwargs
