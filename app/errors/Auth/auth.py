from app.errors.conflict import ConflictError
from app.errors.base import AppError

class EmailAlreadyRegisteredError(ConflictError):
    code = "email_already_registered"
    message = "This email is already registered."

class CompanySlugTakenError(ConflictError):
    code = "company_slug_taken"
    message = "Could not create the company. Please try again."


class InvalidCredentialsError(AppError):
    status_code = 401
    code = "invalid_credentials"
    message = "Invalid email or password."

class NotAuthenticatedError(InvalidCredentialsError):
    code = "not_authenticated"