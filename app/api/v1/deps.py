from app.api.deps import get_db
from app.controllers.Auth.auth import AuthController
from app.services.AuthService.signup import SignupService
from app.repositories.CompanyRepository.company import CompanyRepository
from app.repositories.UserRepository.user import UserRepository

def get_auth_controller() -> AuthController:
    return AuthController(SignupService(CompanyRepository(), UserRepository()))

__all__ = [
    "get_db",
    "get_auth_controller"
    ]
