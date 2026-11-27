from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str


class DatabaseUnavailableResponse(BaseModel):
    detail: Literal["Database unavailable"] = "Database unavailable"
    code: Literal["DATABASE_UNAVAILABLE"] = "DATABASE_UNAVAILABLE"
