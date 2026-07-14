from pydantic import BaseModel, EmailStr, Field, validator, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum
import re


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

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        if v is None or v == '':
            return v
        # Remove spaces and special characters
        cleaned = re.sub(r'[\s\-\(\)\+]', '', v)
        if not re.match(r'^[0-9]{10}$', cleaned):
            raise ValueError('Phone number must be 10 digits')
        return v

    @field_validator('pan_number')
    @classmethod
    def validate_pan(cls, v):
        if v is None or v == '':
            return v
        cleaned = v.upper().strip()
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', cleaned):
            raise ValueError('PAN number must be in format ABCDE1234F')
        return cleaned

    @field_validator('gst_number')
    @classmethod
    def validate_gst(cls, v):
        if v is None or v == '':
            return v
        cleaned = v.upper().strip()
        # GST format: 22ABCDE1234F1Z5
        if not re.match(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$', cleaned):
            raise ValueError('Invalid GST number format (e.g., 22ABCDE1234F1Z5)')
        return cleaned

    @field_validator('dob')
    @classmethod
    def validate_dob(cls, v):
        if v is None or v == '':
            return v
        # If it's a string, try to parse it
        if isinstance(v, str):
            try:
                # Try to parse ISO format
                if 'T' in v:
                    return datetime.fromisoformat(v)
                else:
                    return datetime.fromisoformat(f"{v}T00:00:00")
            except ValueError:
                raise ValueError('Invalid date format. Use YYYY-MM-DD')
        return v

    @field_validator('fee_amount')
    @classmethod
    def validate_fee_amount(cls, v):
        if v is None:
            return v
        if v < 0:
            raise ValueError('Fee amount cannot be negative')
        return v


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