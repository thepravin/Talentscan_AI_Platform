from app.errors.conflict import ConflictError


class EmailAlreadyRegisteredError(ConflictError):
    code = "email_already_registered"
    message = "This email is already registered."

class CompanySlugTakenError(ConflictError):
    code = "company_slug_taken"
    message = "Could not create the company. Please try again."