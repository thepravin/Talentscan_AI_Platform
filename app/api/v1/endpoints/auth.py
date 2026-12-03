from typing import Annotated
from fastapi import status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter

from app.api.v1.deps import get_auth_controller, get_db, get_current_user_details
from app.schemas.Authentication.auth_schema import SignupRequest, SignupResponse, LoginResponse, LoginRequest, MeResponse
from app.errors.common.errors import VALIDATION_ERROR_RESPONSE, SIGNUP_ERROR_RESPONSES, LOGIN_ERROR_RESPONSES
from app.controllers.Auth.auth import AuthController
from app.models.user import Users
from app.models.company import Companies
from app.schemas.errors import ErrorResponse


auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
    response_model=SignupResponse,
    responses={**VALIDATION_ERROR_RESPONSE, **SIGNUP_ERROR_RESPONSES},
)
async def signup(
    data:SignupRequest,
    session: Annotated[AsyncSession, Depends(get_db) ],
    controller: Annotated[AuthController, Depends(get_auth_controller)]
) -> Users:
    return await controller.signup(session, data)


@auth_router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=LoginResponse,
    responses={**VALIDATION_ERROR_RESPONSE, **LOGIN_ERROR_RESPONSES},
)
async def login(
    data:LoginRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
    controller: Annotated[AuthController, Depends(get_auth_controller)]
) -> LoginResponse:
    return await controller.login(session, data)


@auth_router.get(
    "/me",
    response_model=MeResponse ,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model":ErrorResponse,
            "description":"Authentication required.",
        }
    }
)
async def me(
    account: Annotated[
        tuple[Users, Companies],
        Depends(get_current_user_details)
    ]
) -> MeResponse:
    user, company = account

    return MeResponse(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        company_name=company.name,
        phone=user.phone,
        role=user.role,
    )