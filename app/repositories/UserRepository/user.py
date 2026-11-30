from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Users

class UserRepository:
    async def create(
        self,
        session: AsyncSession,
        *,
        email: str,
        password_hash: str,
        first_name: str,
        last_name: str,
        phone: str | None=None,
        role: str,
        company_id:int,
    ) -> Users:
        user = Users(
            email=email,
            password_hash=password_hash,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            role=role,
            is_active=1,
            company_id=company_id
        )
        session.add(user)
        await session.flush()
        return user