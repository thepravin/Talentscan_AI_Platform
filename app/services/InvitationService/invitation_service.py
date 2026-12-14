import asyncio
import logging
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from kombu.exceptions import OperationalError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import hash_invitation_token, hash_password
from app.errors.Invitation.invitation import (
    AdminRequiredError,
    InvitationAlreadyPendingError,
    UserAlreadyExistsError,
    InvalidInvitationError
)
from app.models.invitation import Invitations
from app.models.user import Users
from app.repositories.InvitationRepository.invitation import InvitationRepository
from app.repositories.UserRepository.user import UserRepository
from app.schemas.Invitations.invitation_schema import CreateInvitationRequest, AcceptInvitationRequest
from app.workers.tasks import send_email_task

logger = logging.getLogger(__name__)


class InvitationService:
    def __init__(
        self,
        invitation_repo: InvitationRepository,
        user_repo: UserRepository,
        settings: Settings,
    ) -> None:
        self._invitation_repo = invitation_repo
        self._user_repo = user_repo
        self._settings = settings

    async def create_invitation(
        self,
        session: AsyncSession,
        current_user: Users,
        data: CreateInvitationRequest,
    ) -> Invitations:
        if current_user.role != "admin":
            raise AdminRequiredError()

        if await self._user_repo.get_by_email(session, data.email):
            raise UserAlreadyExistsError()

        token = secrets.token_urlsafe(32)
        now = datetime.now(UTC)
        expires_at = now + timedelta(hours=self._settings.invitation_expire_hours)

        try:
            existing = await self._invitation_repo.get_open_by_email(
                session, company_id=current_user.company_id, email=data.email
            )
            if existing:
                if existing.expires_at > now:
                    raise InvitationAlreadyPendingError()
                existing.revoked_at = now  # expired: retire it so a new one is allowed
                await session.flush()

            invitation = await self._invitation_repo.create(
                session,
                company_id=current_user.company_id,
                invited_by_user_id=current_user.id,
                email=data.email,
                role=data.role,
                token_hash=hash_invitation_token(token),
                expires_at=expires_at,
            )
            await session.commit()
        except IntegrityError as exc:
            await session.rollback()
            diag = getattr(exc.orig, "diag", None)
            if getattr(diag, "constraint_name", None) == "uq_invitation_open_email":
                raise InvitationAlreadyPendingError() from exc
            raise

        self._queue_invitation_email(invitation, token)
        return invitation

    def _queue_invitation_email(self, invitation: Invitations, token: str) -> None:
        link = (
            f"{self._settings.frontend_base_url.rstrip('/')}"
            f"/accept-invitation?{urlencode({'token': token})}"
        )
        body = (
            "You have been invited to join TalentScan.\n\n"
            f"Accept the invitation here: {link}\n\n"
            f"This link expires on {invitation.expires_at:%Y-%m-%d %H:%M} UTC."
        )
        try:
            send_email_task.apply_async(
                args=[invitation.email, "You're invited to TalentScan", body],
                argsrepr="[redacted]",
            )
        except OperationalError:
            # The invitation is saved; only the queueing failed. Never log the link.
            logger.exception("Could not queue invitation email, invitation_id=%s", invitation.id)


    async def accept_invitation(self, session:AsyncSession, data: AcceptInvitationRequest) -> Users:
        now = datetime.now(UTC)
        invitation = await self._invitation_repo.get_by_token_hash(
            session=session,
            token_hash=hash_invitation_token(data.token)
        )

        if (
            invitation is None
            or invitation.accepted_at is not None
            or invitation.revoked_at is not None
            or invitation.deleted_at is not None
            or invitation.expires_at <= now
        ):
            raise InvalidInvitationError()

        if await self._user_repo.get_by_email(session, invitation.email):
            raise UserAlreadyExistsError()

        password_hash = await asyncio.to_thread(hash_password, data.password)

        try:
            user = await self._user_repo.create(
                session,
                email=invitation.email,
                password_hash=password_hash,
                first_name=data.first_name,
                last_name=data.last_name,
                role=invitation.role,
                company_id=invitation.company_id,
            )

            await self._invitation_repo.mark_accepted(session, invitation, now)
            await session.commit()

        except IntegrityError as exc:
            await session.rollback()
            diag = getattr(exc.orig, "diag", None)
            if getattr(diag, "constraint_name", None) == "user_email":
                raise UserAlreadyExistsError() from exc

            raise

        return user