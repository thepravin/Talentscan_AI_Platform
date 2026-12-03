from app.api.deps import get_db
from app.controllers.Auth.auth import AuthController
from app.services.AuthService.auth import AuthService
from app.repositories.CompanyRepository.company import CompanyRepository
from app.repositories.UserRepository.user import UserRepository
from app.core.config import get_settings

def get_auth_controller() -> AuthController:
    return AuthController(AuthService(CompanyRepository(), UserRepository(), get_settings()))

__all__ = [
    "get_db",
    "get_auth_controller"
    ]
