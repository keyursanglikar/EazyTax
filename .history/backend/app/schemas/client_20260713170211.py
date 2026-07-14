from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum


class ClientStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    SUSPENDED = "suspended"


class ClientType(str, Enum):
    INDIVIDUAL = "Individual"
    BUSINESS = "Business"
    HUF = "HUF"
    PARTNERSHIP = "Partnership"
    COMPANY = "Company"
    LLP = "LLP"


class DocumentStatus(str, Enum):
    PENDING_UPLOAD = "pending_upload"
    UPLOADED = "uploaded"
    APPROVED = "approved"
    REJECTED = "rejected"
    RE_UPLOAD = "re_upload_required"


class FeeStatus(str, Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    OVERDUE = "overdue"


class ClientBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    client_type: ClientType = ClientType.INDIVIDUAL
    pan_number: Optional[str] = Field(None, max_length=20)
    aadhaar_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    business_name: Optional[str] = Field(None, max_length=255)
    gst_number: Optional[str] = Field(None, max_length=50)
    dob: Optional[datetime] = None
    
    # Documents required
    documents_required: Optional[List[str]] = []


class ClientCreate(ClientBase):
    send_credentials: bool = True
    financial_year: Optional[str] = None
    fee_amount: Optional[Decimal] = Field(None, ge=0)


class ClientUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    client_type: Optional[ClientType] = None
    pan_number: Optional[str] = Field(None, max_length=20)
    aadhaar_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    business_name: Optional[str] = Field(None, max_length=255)
    gst_number: Optional[str] = Field(None, max_length=50)
    dob: Optional[datetime] = None
    status: Optional[ClientStatus] = None
    total_fee: Optional[Decimal] = None
    fee_status: Optional[FeeStatus] = None
    fee_confirmed: Optional[bool] = None


class ClientResponse(ClientBase):
    id: int
    user_id: int
    username: Optional[str] = None
    status: ClientStatus
    is_verified: bool
    total_fee: Decimal
    paid_fee: Decimal
    pending_fee: Decimal
    fee_status: FeeStatus
    fee_confirmed: bool
    fee_confirmed_at: Optional[datetime] = None
    documents_required: List[str] = []
    documents_uploaded: List[str] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ClientStatusUpdate(BaseModel):
    status: ClientStatus


class ClientFeeUpdate(BaseModel):
    total_fee: Decimal = Field(..., ge=0)
    fee_status: Optional[FeeStatus] = None


class ClientFeeConfirmation(BaseModel):
    confirmed: bool