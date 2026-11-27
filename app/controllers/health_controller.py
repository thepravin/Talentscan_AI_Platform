from app.services.health_service import HealthService


class HealthController:
    def __init__(self, service: HealthService) -> None:
        self._service = service

    async def is_database_available(self) -> bool:
        return await self._service.is_database_available()
