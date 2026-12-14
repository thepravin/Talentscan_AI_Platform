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

CREATE_INVITATION_ERROR_RESPONSES = {
    401: {
        "model": ErrorResponse,
        "description": "Authentication required.",
    },
    403: {
        "model": ErrorResponse,
        "description": "Only an admin can invite users.",
    },
    409: {
        "model": ErrorResponse,
        "description": "The user already exists, or an invitation is already pending.",
    },
}

ACCEPT_INVITATION_ERROR_RESPONSES = {
   409: {
           "model": ErrorResponse,
           "description": "The user already exists, or an invitation is already pending.",
       },

    400 :{
        "model": ErrorResponse,
        "description":"This invitation is invalid."
    }
}

LOGIN_ERROR_RESPONSES = {
    401: {
        "model": ErrorResponse,
        "description": "Invalid email or password.",
    },
}
