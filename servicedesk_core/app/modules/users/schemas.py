from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Literal

RoleType = Literal["client", "agent", "admin"]

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4, max_length=100)
    full_name: str = Field(min_length=2, max_length=150)
    role: RoleType = "client"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: RoleType
    is_active: bool

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
