from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ClientStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


class ClientType(str, Enum):
    INDIVIDUAL = "Individual"
    BUSINESS = "Business"


class ClientBase(BaseModel):
    name: str = Field(..., min_length=2)
    email: EmailStr
    phone: Optional[str] = None
    client_type: ClientType = ClientType.INDIVIDUAL
    pan_number: Optional[str] = None
    aadhaar_number: Optional[str] = None
    address: Optional[str] = None
    business_name: Optional[str] = None
    gst_number: Optional[str] = None
    dob: Optional[datetime] = None


class ClientCreate(ClientBase):
    send_credentials: bool = True


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    client_type: Optional[ClientType] = None
    pan_number: Optional[str] = None
    aadhaar_number: Optional[str] = None
    address: Optional[str] = None
    business_name: Optional[str] = None
    gst_number: Optional[str] = None
    dob: Optional[datetime] = None
    status: Optional[ClientStatus] = None


class ClientResponse(ClientBase):
    id: int
    user_id: int
    username: Optional[str] = None
    status: ClientStatus
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ClientCredentials(BaseModel):
    username: str
    password: str
    email: EmailStr


class ClientStatusUpdate(BaseModel):
    status: ClientStatus