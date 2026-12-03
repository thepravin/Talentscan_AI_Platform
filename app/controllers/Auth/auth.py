from sqlalchemy.ext.asyncio import AsyncSession
from app.services.AuthService.auth import AuthService, SignupRequest,LoginRequest, LoginResponse
from app.models.user import Users
from app.models.company import Companies


class AuthController:
    def __init__(self, auth_service: AuthService) -> None:
        self._auth_service = auth_service

    async def signup(self, session: AsyncSession, data: SignupRequest) -> Users:
        return await self._auth_service.signup(session, data)

    async def login(self, session: AsyncSession, data: LoginRequest ) -> LoginResponse:
        return await self._auth_service.login(session, data)

    async def get_current_account(self, session:AsyncSession, user_id:int)->tuple[Users, Companies]:
        return await self._auth_service.get_current_account(session, user_id)