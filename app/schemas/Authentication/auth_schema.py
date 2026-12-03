from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator




class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name:str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    company_name: str = Field(min_length=1, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=30)

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, value:str)->str:
        return value.strip().lower()

    @field_validator("first_name", "last_name", "company_name", mode="before")
    @classmethod
    def trim_names(cls, value:object)->object:
        if isinstance(value, str):
            return value.strip()
        return value


class SignupResponse(BaseModel):
    id: int
    email: EmailStr
    role: Literal["admin"]
    company_id:int
    is_active:bool

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email:EmailStr
    password:str

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, value:str)->str:
        return value.strip().lower()

class LoginResponse(BaseModel):
    access_token:str
    token_type: Literal["bearer"] = "bearer"
    role: Literal["admin", "hr", "recruiter"]
    is_active:bool

    model_config=ConfigDict(from_attributes=True)


class MeResponse(BaseModel):
    id:int
    email: EmailStr
    first_name:str 
    last_name: str 
    company_name: str
    phone: Optional[str] 
    role: Literal["admin", "hr", "recruiter"]
    
    model_config=ConfigDict(from_attributes=True)