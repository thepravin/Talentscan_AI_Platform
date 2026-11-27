from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.controllers.health_controller import HealthController
from app.repositories.health_repository import HealthRepository
from app.services.health_service import HealthService


def get_health_controller(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> HealthController:
    return HealthController(HealthService(HealthRepository(session)))
