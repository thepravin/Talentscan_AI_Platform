from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user_details, get_db, get_invitation_controller
from app.controllers.Invitation.invitation import InvitationController
from app.errors.common.errors import CREATE_INVITATION_ERROR_RESPONSES, VALIDATION_ERROR_RESPONSE, ACCEPT_INVITATION_ERROR_RESPONSES
from app.models.company import Companies
from app.models.invitation import Invitations
from app.models.user import Users
from app.schemas.Invitations.invitation_schema import CreateInvitationRequest, InvitationResponse, AcceptInvitationResponse, AcceptInvitationRequest

invitation_router = APIRouter(prefix="/invitations", tags=["invitations"])


@invitation_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=InvitationResponse,
    responses={**VALIDATION_ERROR_RESPONSE, **CREATE_INVITATION_ERROR_RESPONSES},
)
async def create_invitation(
    data: CreateInvitationRequest,
    account: Annotated[tuple[Users, Companies], Depends(get_current_user_details)],
    session: Annotated[AsyncSession, Depends(get_db)],
    controller: Annotated[InvitationController, Depends(get_invitation_controller)],
) -> Invitations:
    current_user, _company = account
    return await controller.create_invitation(session, current_user, data)

@invitation_router.post(
    "/accept",
    status_code=201,
    response_model=AcceptInvitationResponse,
    responses={**VALIDATION_ERROR_RESPONSE, **ACCEPT_INVITATION_ERROR_RESPONSES},
)
async def accept_invitation(
    data: AcceptInvitationRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
    controller: Annotated[InvitationController, Depends(get_invitation_controller)],
):
    return await controller.accept_invitation(session, data)