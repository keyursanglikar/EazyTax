from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Any, List, Optional
from decimal import Decimal
from datetime import datetime
import asyncio

from app.core.database import get_db
from app.core.dependencies import get_current_ca, get_current_user
from app.models.user import User
from app.models.client import ClientStatus, FeeStatus
from app.models.fy_master import FYMaster
from app.schemas.client import (
    ClientCreate, 
    ClientUpdate, 
    ClientResponse,
    ClientStatusUpdate,
    ClientFeeUpdate,
    ClientFeeConfirmation
)
from app.schemas.document import (
    DocumentResponse,
    DocumentUploadRequest,
    DocumentStatusUpdate
)
from app.services.client_service import ClientService
from app.services.document_service import DocumentService
from app.services.email_service import EmailService
from app.services.email_queue import EmailQueueService
import logging

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/clients", tags=["Clients"])


@router.post("/", response_model=ClientResponse)
async def create_client(
    client_data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Create a new client for the CA"""
    try:
        # Check if financial year exists
        if client_data.financial_year:
            fy = db.query(FYMaster).filter(FYMaster.year == client_data.financial_year).first()
            if not fy:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Financial year {client_data.financial_year} not found"
                )
        
        client, password = ClientService.create_client(db, current_user, client_data)
        
        # Send credentials email if requested
        if client_data.send_credentials:
            # Send email asynchronously (non-blocking)
            asyncio.create_task(
                EmailService.send_client_credentials(
                    to_email=client.email,
                    name=client.name,
                    username=client.username,
                    password=password,
                    ca_email=current_user.email,
                    ca_name=current_user.name or "CA Firm",
                    ca_phone=current_user.phone
                )
            )
            logger.info(f"📧 Credentials queued for {client.email}")
        
        return client
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[ClientResponse])
async def get_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    status: Optional[ClientStatus] = None,
    fee_status: Optional[FeeStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Get all clients for the CA"""
    clients = ClientService.get_clients(
        db, 
        current_user.id, 
        skip=skip, 
        limit=limit,
        search=search,
        status=status,
        fee_status=fee_status
    )
    return clients


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Get a specific client"""
    client = ClientService.get_client(db, client_id, current_user.id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.put("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Update a client"""
    client = ClientService.update_client(db, client_id, current_user.id, client_data)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.patch("/{client_id}/status", response_model=ClientResponse)
async def update_client_status(
    client_id: int,
    status_data: ClientStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Update client status"""
    client = ClientService.update_client_status(
        db, 
        client_id, 
        current_user.id, 
        status_data.status
    )
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.patch("/{client_id}/fee", response_model=ClientResponse)
async def update_client_fee(
    client_id: int,
    fee_data: ClientFeeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Update client fee amount"""
    client = ClientService.update_client(
        db, 
        client_id, 
        current_user.id, 
        ClientUpdate(total_fee=fee_data.total_fee, fee_status=fee_data.fee_status)
    )
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.post("/{client_id}/confirm-fee", response_model=ClientResponse)
async def confirm_client_fee(
    client_id: int,
    confirmation: ClientFeeConfirmation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Confirm fee payment for client"""
    client = ClientService.confirm_fee(db, client_id, current_user.id, confirmation.confirmed)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.delete("/{client_id}")
async def delete_client(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Delete a client"""
    deleted = ClientService.delete_client(db, client_id, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return {"message": "Client deleted successfully"}


@router.post("/{client_id}/send-credentials")
async def send_client_credentials(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Resend client credentials"""
    client = ClientService.get_client(db, client_id, current_user.id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Generate new password
    import secrets
    import string
    password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
    
    from app.core.security import get_password_hash
    client.hashed_password = get_password_hash(password)
    db.commit()
    
    # Send credentials email
    asyncio.create_task(
        EmailService.send_client_credentials(
            to_email=client.email,
            name=client.name,
            username=client.username,
            password=password,
            ca_email=current_user.email,
            ca_name=current_user.name or "CA Firm"
        )
    )
    
    return {"message": "Credentials sent successfully"}


# ============ Document Management ============

@router.post("/documents/request", response_model=DocumentResponse)
async def request_document(
    request: DocumentUploadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Request a document from a client"""
    try:
        doc = DocumentService.create_document_request(db, current_user.id, request)
        return doc
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/documents/{document_id}/upload")
async def upload_document(
    document_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Upload a document (CA uploads on behalf of client)"""
    doc = DocumentService.get_document(db, document_id, current_user.id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Here you would upload to Google Drive or local storage
    file_data = {
        'filename': file.filename,
        'size': 0,
        'type': file.content_type,
        'gdrive_file_id': None,
        'gdrive_web_link': None,
        'local_path': None
    }
    
    updated_doc = DocumentService.upload_document(
        db, document_id, current_user.id, file_data, uploaded_by="ca"
    )
    
    if not updated_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    return updated_doc


@router.patch("/documents/{document_id}/status", response_model=DocumentResponse)
async def update_document_status(
    document_id: int,
    status_data: DocumentStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Update document status (approve/reject)"""
    doc = DocumentService.update_document_status(
        db, 
        document_id, 
        current_user.id, 
        status_data.status,
        status_data.remarks
    )
    
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    return doc


@router.get("/{client_id}/documents", response_model=List[DocumentResponse])
async def get_client_documents(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Get all documents for a client"""
    docs = DocumentService.get_client_documents(db, client_id, current_user.id)
    return docs


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Delete a document"""
    deleted = DocumentService.delete_document(db, document_id, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return {"message": "Document deleted successfully"}


@router.post("/documents/{document_id}/confirm-fee")
async def confirm_document_fee(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Confirm fee for a document"""
    doc = DocumentService.confirm_fee_for_document(db, document_id, current_user.id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return doc