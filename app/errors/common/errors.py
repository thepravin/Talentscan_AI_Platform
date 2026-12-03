from app.schemas.errors import ErrorResponse, ValidationErrorResponse


VALIDATION_ERROR_RESPONSE = {
    422: {
        "model": ValidationErrorResponse,
        "description": "The request body is missing or invalid.",
    },
}

SIGNUP_ERROR_RESPONSES = {
    409: {
        "model": ErrorResponse,
        "description": "Email already registered, or the company could not be created.",
    },
}

LOGIN_ERROR_RESPONSES = {
    401: {
        "model": ErrorResponse,
        "description": "Invalid email or password.",
    },
}
