from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Any, List, Optional

from app.core.database import get_db
from app.core.dependencies import get_current_ca
from app.models.user import User
from app.models.client import ClientStatus
from app.schemas.client import (
    ClientCreate, 
    ClientUpdate, 
    ClientResponse,
    ClientStatusUpdate
)
from app.services.client_service import ClientService
from app.services.email_service import EmailService

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.post("/", response_model=ClientResponse)
async def create_client(
    client_data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Create a new client for the CA"""
    try:
        client, password = ClientService.create_client(db, current_user, client_data)
        
        # Send credentials email if requested
        if client_data.send_credentials:
            await EmailService.send_client_credentials(
                email=client.email,
                name=client.name,
                username=client.username,
                password=password
            )
        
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
        status=status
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
    await EmailService.send_client_credentials(
        email=client.email,
        name=client.name,
        username=client.username,
        password=password
    )
    
    return {"message": "Credentials sent successfully"}