from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Any, List, Optional

from app.core.database import get_db
from app.core.dependencies import get_current_super_admin
from app.models.user import User, UserRole
from app.models.client import ClientMaster, ClientStatus
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.schemas.client import ClientCreate, ClientResponse, ClientStatusUpdate
from app.services.auth_service import AuthService
from app.services.client_service import ClientService
from app.services.email_service import EmailService
from app.core.security import get_password_hash

router = APIRouter(prefix="/super-admin", tags=["Super Admin"])

# ============ CA User Management ============

@router.post("/ca-users", response_model=UserResponse)
async def create_ca_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Create a new CA user (Super Admin only)"""
    # Check if user exists
    existing = db.query(User).filter(
        (User.email == user_data.email) | (User.username == user_data.email)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.email,
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=hashed_password,
        role=UserRole(user_data.role) if user_data.role else UserRole.CA,
        is_super_admin=False,
        is_verified=True,
        is_active=True
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Send credentials email
    await EmailService.send_ca_credentials(
        email=db_user.email,
        name=db_user.name,
        username=db_user.username,
        password=user_data.password
    )
    
    return db_user


@router.get("/ca-users", response_model=List[UserResponse])
async def get_ca_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get all CA users (Super Admin only)"""
    query = db.query(User).filter(User.role == UserRole.CA)
    
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%")) |
            (User.firm_name.ilike(f"%{search}%"))
        )
    
    users = query.offset(skip).limit(limit).all()
    return users


@router.get("/ca-users/{user_id}", response_model=UserResponse)
async def get_ca_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get a specific CA user (Super Admin only)"""
    user = db.query(User).filter(
        User.id == user_id,
        User.role == UserRole.CA
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    return user


@router.put("/ca-users/{user_id}", response_model=UserResponse)
async def update_ca_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Update a CA user (Super Admin only)"""
    user = db.query(User).filter(
        User.id == user_id,
        User.role == UserRole.CA
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    update_data = user_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)
    
    return user


@router.delete("/ca-users/{user_id}")
async def delete_ca_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Delete a CA user (Super Admin only)"""
    user = db.query(User).filter(
        User.id == user_id,
        User.role == UserRole.CA
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "CA user deleted successfully"}


@router.post("/ca-users/{user_id}/toggle-status")
async def toggle_ca_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Toggle CA user active status (Super Admin only)"""
    user = db.query(User).filter(
        User.id == user_id,
        User.role == UserRole.CA
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    user.is_active = not user.is_active
    db.commit()
    
    return {
        "message": f"CA user {'activated' if user.is_active else 'deactivated'} successfully",
        "is_active": user.is_active
    }


@router.post("/ca-users/{user_id}/reset-password")
async def reset_ca_user_password(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Reset CA user password (Super Admin only)"""
    user = db.query(User).filter(
        User.id == user_id,
        User.role == UserRole.CA
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    # Generate new password
    import secrets
    import string
    new_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
    
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    # Send new credentials email
    await EmailService.send_ca_credentials(
        email=user.email,
        name=user.name,
        username=user.username,
        password=new_password
    )
    
    return {"message": "Password reset successfully. New credentials sent via email."}


# ============ Client Management (For Super Admin to create clients for any CA) ============

@router.post("/clients", response_model=ClientResponse)
async def create_client_for_ca(
    client_data: ClientCreate,
    ca_user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Create a new client for a specific CA (Super Admin only)"""
    # Verify CA exists
    ca_user = db.query(User).filter(
        User.id == ca_user_id,
        User.role == UserRole.CA
    ).first()
    
    if not ca_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CA user not found"
        )
    
    try:
        client, password = ClientService.create_client(db, ca_user, client_data)
        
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


@router.get("/clients", response_model=List[ClientResponse])
async def get_all_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    status: Optional[ClientStatus] = None,
    ca_user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get all clients across all CAs (Super Admin only)"""
    query = db.query(ClientMaster)
    
    if ca_user_id:
        query = query.filter(ClientMaster.user_id == ca_user_id)
    
    if search:
        query = query.filter(
            (ClientMaster.name.ilike(f"%{search}%")) |
            (ClientMaster.email.ilike(f"%{search}%")) |
            (ClientMaster.phone.ilike(f"%{search}%")) |
            (ClientMaster.pan_number.ilike(f"%{search}%"))
        )
    
    if status:
        query = query.filter(ClientMaster.status == status)
    
    clients = query.offset(skip).limit(limit).all()
    return clients


@router.get("/clients/{client_id}", response_model=ClientResponse)
async def get_client_by_id(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get a specific client by ID (Super Admin only)"""
    client = db.query(ClientMaster).filter(ClientMaster.id == client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    return client


@router.put("/clients/{client_id}", response_model=ClientResponse)
async def update_client_by_super_admin(
    client_id: int,
    client_data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Update a client (Super Admin only)"""
    client = db.query(ClientMaster).filter(ClientMaster.id == client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    update_data = client_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(client, key, value)
    
    db.commit()
    db.refresh(client)
    
    return client


@router.patch("/clients/{client_id}/status", response_model=ClientResponse)
async def update_client_status_by_super_admin(
    client_id: int,
    status_data: ClientStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Update client status (Super Admin only)"""
    client = db.query(ClientMaster).filter(ClientMaster.id == client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    client.status = status_data.status
    db.commit()
    db.refresh(client)
    
    return client


@router.delete("/clients/{client_id}")
async def delete_client_by_super_admin(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Delete a client (Super Admin only)"""
    client = db.query(ClientMaster).filter(ClientMaster.id == client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    db.delete(client)
    db.commit()
    
    return {"message": "Client deleted successfully"}


@router.post("/clients/{client_id}/resend-credentials")
async def resend_client_credentials(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Resend client credentials (Super Admin only)"""
    client = db.query(ClientMaster).filter(ClientMaster.id == client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Generate new password
    import secrets
    import string
    new_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
    
    from app.core.security import get_password_hash
    client.hashed_password = get_password_hash(new_password)
    db.commit()
    
    # Send credentials email
    await EmailService.send_client_credentials(
        email=client.email,
        name=client.name,
        username=client.username,
        password=new_password
    )
    
    return {"message": "Credentials sent successfully"}


@router.get("/stats", response_model=dict)
async def get_super_admin_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get super admin dashboard statistics"""
    total_cas = db.query(User).filter(User.role == UserRole.CA).count()
    active_cas = db.query(User).filter(
        User.role == UserRole.CA,
        User.is_active == True
    ).count()
    
    total_clients = db.query(ClientMaster).count()
    active_clients = db.query(ClientMaster).filter(
        ClientMaster.status == ClientStatus.ACTIVE
    ).count()
    pending_clients = db.query(ClientMaster).filter(
        ClientMaster.status == ClientStatus.PENDING
    ).count()
    
    return {
        "total_cas": total_cas,
        "active_cas": active_cas,
        "total_clients": total_clients,
        "active_clients": active_clients,
        "pending_clients": pending_clients
    }