from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.errors.base import AppError
from app.schemas.errors import ErrorResponse, ValidationErrorResponse


async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(code= exc.code, message= exc.message).model_dump(),
    )

async def handle_validation_error(request: Request, exc: RequestValidationError) ->JSONResponse:
    return JSONResponse(
        status_code=422,
        content=ValidationErrorResponse(
            code="validation_error",
            message="The request body is invalid",
            errors=[
                {
                    "field":".".join(str(p) for p in err["loc"][1:]) or "body",
                    "message": err["msg"]
                }
                for err in exc.errors()
            ]
        ).model_dump()
    )

def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
