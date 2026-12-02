
import asyncio

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.errors.Auth.signup_errors import EmailAlreadyRegisteredError, CompanySlugTakenError
from app.models.user import Users
from app.repositories.CompanyRepository.company import CompanyRepository
from app.repositories.UserRepository.user import UserRepository
from app.schemas.Authentication.auth_schema import SignupRequest
from app.utils.make_slug import make_slug


_MAX_SLUG_ATTEMPTS = 3

def _constraint_name(exc: IntegrityError) -> str | None:
    diag = getattr(exc.orig, "diag", None)
    return getattr(diag, "constraint_name", None)


class SignupService:

    def __init__(self, company_repo: CompanyRepository, user_repo: UserRepository) ->None:
        self._company_repo=company_repo
        self._user_repo=user_repo


    async def signup(self, session:AsyncSession, data:SignupRequest) -> Users:
        password_hash = await asyncio.to_thread(hash_password, data.password)

        for _ in range(_MAX_SLUG_ATTEMPTS):
            try:
                async with session.begin():
                    slug = make_slug(data.company_name)
                    company = await self._company_repo.create_company(
                        session, name=data.company_name, slug=slug
                    )
    
                    user = await self._user_repo.create(
                        session,
                        email=data.email,
                        password_hash=password_hash,
                        first_name=data.first_name,
                        last_name=data.last_name,
                        phone=data.phone,
                        role="admin",
                        company_id=company.id,
                    )
            
            except IntegrityError as exc:
                    constraint = _constraint_name(exc)
                    if constraint == "user_email":
                        raise EmailAlreadyRegisteredError() from exc
                    if constraint == "company_slug":
                        continue

                    raise
        
            return user

        raise CompanySlugTakenError()