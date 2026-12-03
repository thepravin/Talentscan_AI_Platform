
import asyncio

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import hash_password, verify_password, create_access_token
from app.errors.Auth.auth import EmailAlreadyRegisteredError, CompanySlugTakenError, InvalidCredentialsError, NotAuthenticatedError
from app.models.user import Users
from app.models.company import Companies
from app.repositories.CompanyRepository.company import CompanyRepository
from app.repositories.UserRepository.user import UserRepository
from app.schemas.Authentication.auth_schema import SignupRequest, LoginRequest, LoginResponse, MeResponse
from app.utils.make_slug import make_slug
from app.utils.constants import _DUMMY_HASH


_MAX_SLUG_ATTEMPTS = 3

def _constraint_name(exc: IntegrityError) -> str | None:
    diag = getattr(exc.orig, "diag", None)
    return getattr(diag, "constraint_name", None)


class AuthService:

    def __init__(self, company_repo: CompanyRepository, user_repo: UserRepository, settings:Settings) ->None:
        self._company_repo=company_repo
        self._user_repo=user_repo
        self._settings=settings


    def _is_account_usable(self, user:Users, company:Companies) -> bool:
        return (
            user.is_active == 1
            and company.is_active == 1
            and user.deleted_at is None
            and company.deleted_at is None
        )
         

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


    async def login(self, session: AsyncSession, data: LoginRequest):
            record = await self._user_repo.get_login_record(session, data.email)
            user, company = record if record else (None, None)

            stored_hash = user.password_hash if user else _DUMMY_HASH                    
            password_validation = await asyncio.to_thread(verify_password,data.password, stored_hash)

            if record is None:
                raise InvalidCredentialsError()

            if (
                not self._is_account_usable(user, company)
                or not password_validation               
            ):
                raise InvalidCredentialsError() 
                
                                    
        
            token = create_access_token(
                str(user.id),
                user.role,
                True,
                self._settings
            )
        
            return LoginResponse(
                access_token=token,
                token_type="bearer",
                role=user.role,
                is_active=True
            )

    async def get_current_account(self, session: AsyncSession, id:int):
        record = await self._user_repo.get_auth_record_by_user_id(session, id)
        user, company = record if record else (None, None)

        if record is None or not self._is_account_usable(user, company):
             raise NotAuthenticatedError()

        
        return user, company
        
                    
                
