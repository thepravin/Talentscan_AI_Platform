from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.health_deps import get_health_controller
from app.controllers.health_controller import HealthController
from app.core.config import Settings, get_settings
from app.schemas.health_api import DatabaseUnavailableResponse, HealthResponse

healt_router = APIRouter(tags=["health"])


@healt_router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": DatabaseUnavailableResponse}},
)
async def health_check(
    controller: Annotated[HealthController, Depends(get_health_controller)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse | JSONResponse:
    if not await controller.is_database_available():
        return JSONResponse(
            status_code=503, content=DatabaseUnavailableResponse().model_dump()
        )

    return HealthResponse(
        status="ok", version=settings.app_version, environment=settings.environment
    )
