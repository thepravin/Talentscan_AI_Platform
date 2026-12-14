from fastapi import APIRouter

from app.api.v1.endpoints.auth import auth_router
from app.api.v1.endpoints.invitations import invitation_router

v1_api_router = APIRouter()

v1_api_router.include_router(auth_router)
v1_api_router.include_router(invitation_router)
