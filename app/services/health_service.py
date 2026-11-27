from asyncio import timeout

from sqlalchemy.exc import DBAPIError
from sqlalchemy.exc import TimeoutError as SQLAlchemyTimeoutError

from app.repositories.health_repository import HealthRepository


class HealthService:
    def __init__(self, repository: HealthRepository) -> None:
        self._repository = repository

    async def is_database_available(self) -> bool:
        try:
            async with timeout(2):
                await self._repository.check_connection()
        except (DBAPIError, SQLAlchemyTimeoutError, TimeoutError):
            return False
        return True
