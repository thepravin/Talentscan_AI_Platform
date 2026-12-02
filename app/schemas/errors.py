from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    code: str = Field(examples=["email_already_registered"])
    message: str = Field(examples=["This email is already registered."])


class FieldError(BaseModel):
    field: str = Field(examples=["email"])
    message: str = Field(examples=["Field required"])


class ValidationErrorResponse(ErrorResponse):
    code: str = Field(examples=["validation_error"])
    message: str = Field(examples=["The request body is invalid"])
    errors: list[FieldError]



COMMON_ERROR_RESPONSES = {
    409: {
        "model": ErrorResponse,
        "description": "Email already registered, or the company could not be created.",
    },
    422: {
        "model": ValidationErrorResponse,
        "description": "The request body is missing or invalid.",
    },
}