from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import Any
from datetime import datetime

from app.core.database import get_db
from app.core.security import decode_token
from app.schemas.auth import (
    LoginRequest, 
    RegisterRequest, 
    Token,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    RefreshTokenRequest,
    ChangePasswordRequest
)
from app.schemas.user import UserResponse, TokenData
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.client import ClientMaster

router = APIRouter()
security = HTTPBearer()


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Login user and return tokens"""
    user = AuthService.authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token, refresh_token = AuthService.create_tokens(user)
    
    # Log the user role for debugging
    print(f"🔑 User logged in: {user.email}")
    print(f"   Role: {user.role}")
    print(f"   Is Super Admin: {user.is_super_admin}")
    
    # If client logs in, send notification to CA
    if user.role == UserRole.CLIENT:
        try:
            # Find the client record
            client = db.query(ClientMaster).filter(
                ClientMaster.email == user.email
            ).first()
            
            if client:
                # Find the CA
                ca = db.query(User).filter(User.id == client.user_id).first()
                
                if ca and ca.email:
                    login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    # Send notification to CA
                    await EmailService.send_client_login_notification(
                        client_email=client.email,
                        client_name=client.name,
                        ca_email=ca.email,
                        ca_name=ca.name or "CA",
                        login_time=login_time
                    )
                    
                    print(f"📧 Login notification sent to CA: {ca.email}")
        except Exception as e:
            print(f"⚠️ Failed to send login notification: {e}")
            # Don't block login if notification fails
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role,
            "is_super_admin": user.is_super_admin
        }
    }


@router.post("/register", response_model=UserResponse)
async def register(
    register_data: RegisterRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Register a new user"""
    # Check if user exists
    existing = db.query(User).filter(User.email == register_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    user = AuthService.create_user(
        db, 
        register_data.email, 
        register_data.password, 
        register_data.name,
        register_data.phone,
        register_data.role or "CA"
    )
    return user


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Refresh access token"""
    new_access_token = AuthService.refresh_access_token(refresh_data.refresh_token)
    if not new_access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create new refresh token
    payload = decode_token(refresh_data.refresh_token)
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    _, new_refresh_token = AuthService.create_tokens(user)
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role,
            "is_super_admin": user.is_super_admin
        }
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user information"""
    return current_user


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
) -> Any:
    """Logout user (client-side token removal)"""
    return {"message": "Successfully logged out"}


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Send password reset email"""
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # TODO: Send password reset email
    return {"message": "Password reset email sent"}


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Reset password using token"""
    payload = decode_token(request.token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    from app.core.security import get_password_hash
    user.hashed_password = get_password_hash(request.new_password)
    db.commit()
    
    return {"message": "Password reset successfully"}


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """Change user password"""
    from app.core.security import verify_password, get_password_hash
    
    if not verify_password(request.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    current_user.hashed_password = get_password_hash(request.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}