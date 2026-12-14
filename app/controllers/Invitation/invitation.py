from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invitation import Invitations
from app.models.user import Users
from app.schemas.Invitations.invitation_schema import CreateInvitationRequest, AcceptInvitationRequest
from app.services.InvitationService.invitation_service import InvitationService


class InvitationController:
    def __init__(self, invitation_service: InvitationService) -> None:
        self._invitation_service = invitation_service

    async def create_invitation(
        self,
        session: AsyncSession,
        current_user: Users,
        data: CreateInvitationRequest,
    ) -> Invitations:
        return await self._invitation_service.create_invitation(session, current_user, data)

    async def accept_invitation(self, session: AsyncSession, data: AcceptInvitationRequest) -> Users:
        return await self._invitation_service.accept_invitation(session, data)