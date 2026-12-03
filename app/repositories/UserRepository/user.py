from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import Users
from app.models.company import Companies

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


    async def get_by_email(
            self, 
            session:AsyncSession,
            email:str,            
            ) -> Users | None:

        user = await session.execute(select(Users).where(Users.email == email))
        return user.scalar_one_or_none()

    async def get_auth_record_by_user_id(
            self,
            session:AsyncSession,
            id:int,
            ) -> tuple[Users, Companies]|None:
        record = await session.execute(
            select(Users,Companies)
            .join(Companies, Companies.id == Users.company_id)
            .where(Users.id == id)
            )
        return record.one_or_none()

    async def get_login_record(self, session:AsyncSession, email:str)->tuple[Users, Companies]:

        record = await session.execute(
            select(Users, Companies)
            .join(Companies, Companies.id == Users.company_id)
            .where(Users.email == email)
        )

        return record.one_or_none()