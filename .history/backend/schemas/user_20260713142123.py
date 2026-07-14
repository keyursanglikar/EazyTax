from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    SUPER_ADMIN = "SuperAdmin"
    CA = "CA"
    STAFF = "Staff"
    CLIENT = "Client"


class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[UserRole] = UserRole.CA


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    is_super_admin: bool = False


class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    birthdate: Optional[datetime] = None
    profile_picture: Optional[str] = None
    firm_name: Optional[str] = None
    firm_address: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    specialization: Optional[str] = None
    experience: Optional[int] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_super_admin: bool
    is_active: bool
    is_verified: bool
    firm_name: Optional[str] = None
    specialization: Optional[str] = None
    experience: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserInDB(UserResponse):
    hashed_password: str


class TokenData(BaseModel):
    user_id: int
    role: str
    is_super_admin: bool