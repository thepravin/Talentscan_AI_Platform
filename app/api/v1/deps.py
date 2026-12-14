from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.controllers.Auth.auth import AuthController
from app.controllers.Invitation.invitation import InvitationController
from app.services.AuthService.auth import AuthService
from app.services.InvitationService.invitation_service import InvitationService
from app.repositories.InvitationRepository.invitation import InvitationRepository
from app.repositories.CompanyRepository.company import CompanyRepository
from app.repositories.UserRepository.user import UserRepository
from app.core.config import get_settings, Settings
from app.models.user import Users
from app.models.company import Companies
from app.errors.Auth.auth import NotAuthenticatedError
from app.core.security import decode_access_token, InvalidTokenError

bearer_schema = HTTPBearer(auto_error=False)

def get_auth_controller() -> AuthController:
    return AuthController(AuthService(CompanyRepository(), UserRepository(), get_settings()))


def get_invitation_controller() -> InvitationController:
    return InvitationController(
        InvitationService(InvitationRepository(), UserRepository(), get_settings())
    )




# Helpers

async def get_current_user_details(
        credentials: Annotated[
            HTTPAuthorizationCredentials | None,
            Depends(bearer_schema)
            ],

        session: Annotated[AsyncSession, Depends(get_db)],
        settings: Annotated[Settings, Depends(get_settings)],
        controller: Annotated[AuthController, Depends(get_auth_controller)],
) -> tuple[Users,Companies]:
    if credentials is None:
        raise NotAuthenticatedError()

    try:
        subject = decode_access_token(credentials.credentials, settings)
    except (InvalidTokenError, TypeError) as exc:
        raise NotAuthenticatedError() from exc

    if len(subject) > 19 or not subject.isascii() or not subject.isdecimal():
        raise NotAuthenticatedError()


    user_id = int(subject)
    if not 1 <= user_id <= 2**63-1 :
        raise NotAuthenticatedError()


    return await controller.get_current_account(session, user_id)
    




__all__ = [
    "get_db",
    "get_auth_controller",
    "get_invitation_controller",
    "get_current_user_details",
    ]