from app.errors.base import AppError
from app.errors.conflict import ConflictError


class AdminRequiredError(AppError):
    status_code = 403
    code = "admin_required"
    message = "Only an admin can do this."


class UserAlreadyExistsError(ConflictError):
    code = "user_already_exists"
    message = "A user with this email already exists."


class InvitationAlreadyPendingError(ConflictError):
    code = "invitation_already_pending"
    message = "An invitation for this email is already pending."

class InvalidInvitationError(AppError):
    status_code = 400
    code = "invalid_invitation"
    message = "This invitation is invalid or has expired."