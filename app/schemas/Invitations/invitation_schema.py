from typing import Literal
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, field_validator, Field



class CreateInvitationRequest(BaseModel):
    email:EmailStr
    role: Literal['hr','recruiter']

    @field_validator('email', mode='after')
    @classmethod
    def normalize_email(cls, value:str)->str:
        normalized_email = value.strip().lower()
        if len(normalized_email) > 255:
            raise ValueError("Email must be at most 255 characters")
        return normalized_email




class InvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:int
    email:EmailStr
    role:Literal['hr','recruiter']
    status:Literal['pending'] = 'pending'
    expires_at: datetime


class AcceptInvitationRequest(BaseModel):
    token : str = Field(min_length=20, max_length=128)
    first_name: str = Field(min_length=1, max_length=100)
    last_name:str = Field(min_length=1, max_length=100)
    password:str = Field(min_length=8, max_length=128)

    @field_validator("first_name","last_name", mode="before")
    @classmethod
    def strip_names(cls,v):
        return v.strip() if isinstance(v, str) else v

class AcceptInvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:int
    email:EmailStr
    role:Literal["hr", "recruiter"]