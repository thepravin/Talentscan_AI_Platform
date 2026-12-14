from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invitation import Invitations


class InvitationRepository():

    async def create(self, 
               session:AsyncSession,
               *,
               company_id:int,
               invited_by_user_id:int,
               email:str,
               role:str,
               token_hash:str,
               expires_at:datetime,
            ) -> Invitations:
        
        invitation = Invitations(
            company_id=company_id,
            invited_by_user_id=invited_by_user_id,
            email=email,
            role=role,
            token_hash=token_hash,
            expires_at=expires_at
        )

        session.add(invitation)
        await session.flush()

        return invitation

    async def get_open_by_email(
        self,
        session: AsyncSession, 
        *, 
        company_id: int, 
        email: str
    ) -> Invitations | None:
        result = await session.execute(
            select(Invitations).where(
                Invitations.company_id == company_id,
                func.lower(Invitations.email) == email.lower(),
                Invitations.accepted_at.is_(None),
                Invitations.revoked_at.is_(None),
                Invitations.deleted_at.is_(None),
            )
        )
        return result.scalars().first()

    async def get_by_token_hash(self, session: AsyncSession, token_hash: str) -> Invitations | None:
        result = await session.execute(
            select(Invitations)
            .where(Invitations.token_hash == token_hash)
            .with_for_update()          # two people clicking at once can't both accept the same invite
        )
        return result.scalar_one_or_none()

    async def mark_accepted(self, session: AsyncSession, invitation: Invitations, accepted_at: datetime) -> None:
        invitation.accepted_at = accepted_at
        await session.flush()           