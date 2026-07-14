from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum, DECIMAL, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class ClientStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    SUSPENDED = "suspended"


class ClientType(str, enum.Enum):
    INDIVIDUAL = "Individual"
    BUSINESS = "Business"
    HUF = "HUF"
    PARTNERSHIP = "Partnership"
    COMPANY = "Company"
    LLP = "LLP"


class DocumentStatus(str, enum.Enum):
    PENDING_UPLOAD = "pending_upload"
    UPLOADED = "uploaded"
    APPROVED = "approved"
    REJECTED = "rejected"
    RE_UPLOAD = "re_upload_required"


class FeeStatus(str, enum.Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    OVERDUE = "overdue"


class ClientMaster(Base):
    __tablename__ = "client_masters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    username = Column(String(255), unique=True, nullable=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    hashed_password = Column(String(255), nullable=True)
    status = Column(Enum(ClientStatus), default=ClientStatus.PENDING)
    client_type = Column(Enum(ClientType), default=ClientType.INDIVIDUAL)
    pan_number = Column(String(20), nullable=True)
    aadhaar_number = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    business_name = Column(String(255), nullable=True)
    gst_number = Column(String(50), nullable=True)
    dob = Column(DateTime, nullable=True)
    is_verified = Column(Boolean, default=False)
    
    # Fee related fields
    total_fee = Column(DECIMAL(10, 2), default=0.00)
    paid_fee = Column(DECIMAL(10, 2), default=0.00)
    pending_fee = Column(DECIMAL(10, 2), default=0.00)
    fee_status = Column(Enum(FeeStatus), default=FeeStatus.PENDING)
    fee_confirmed = Column(Boolean, default=False)
    fee_confirmed_at = Column(DateTime, nullable=True)
    
    # Document related
    documents_required = Column(JSON, default=list)  # List of required document types
    documents_uploaded = Column(JSON, default=list)  # List of uploaded document IDs
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", backref="clients")
    documents = relationship("Document", backref="client", lazy="dynamic")

    def __repr__(self):
        return f"<Client {self.name} ({self.email})>"


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    client_id = Column(Integer, ForeignKey("client_masters.id", ondelete="CASCADE"), nullable=False)
    fy_id = Column(Integer, ForeignKey("fy_master.id", ondelete="CASCADE"), nullable=False)
    
    document_type = Column(String(100), nullable=False)
    file_title = Column(String(255), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=True)
    file_type = Column(String(50), nullable=True)
    
    status = Column(Enum(DocumentStatus), default=DocumentStatus.PENDING_UPLOAD)
    gdrive_file_id = Column(String(255), nullable=True)
    gdrive_web_link = Column(String(500), nullable=True)
    local_path = Column(String(500), nullable=True)
    
    remarks = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    uploaded_by = Column(String(50), default="client")  # "client" or "ca"
    
    # Fee confirmation tracking
    fee_confirmed = Column(Boolean, default=False)
    fee_confirmed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", backref="documents")
    fy = relationship("FYMaster", backref="documents")

    def __repr__(self):
        return f"<Document {self.file_title} ({self.status})>"