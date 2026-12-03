from typing import Annotated
from fastapi import status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter

from app.api.v1.deps import get_auth_controller, get_db
from app.schemas.Authentication.auth_schema import SignupRequest, SignupResponse, LoginResponse, LoginRequest
from app.errors.common.errors import VALIDATION_ERROR_RESPONSE, SIGNUP_ERROR_RESPONSES, LOGIN_ERROR_RESPONSES
from app.controllers.Auth.auth import AuthController
from app.models.user import Users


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
