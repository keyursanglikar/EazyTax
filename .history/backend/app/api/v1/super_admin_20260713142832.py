from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any, List

from app.core.database import get_db
from app.core.dependencies import get_current_super_admin
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.schemas.client import ClientResponse
from app.services.auth_service import AuthService
from app.core.security import get_password_hash

router = APIRouter(prefix="/super-admin", tags=["Super Admin"])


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
    
    return db_user


@router.get("/ca-users", response_model=List[UserResponse])
async def get_ca_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get all CA users (Super Admin only)"""
    users = db.query(User).filter(User.role == UserRole.CA).offset(skip).limit(limit).all()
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