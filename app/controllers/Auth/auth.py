from sqlalchemy.ext.asyncio import AsyncSession
from app.services.AuthService.signup import SignupService, SignupRequest
from app.models.user import Users


class AuthController:
    def __init__(self, signup_service: SignupService) -> None:
        self._signup_service = signup_service

    async def signup(self, session: AsyncSession, data: SignupRequest) -> Users:
        return await self._signup_service.signup(session, data)