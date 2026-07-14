from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.client import ClientMaster, ClientStatus, ClientType
from app.models.user import User, UserRole
from app.schemas.client import ClientCreate, ClientUpdate
from app.core.security import get_password_hash
from app.services.email_service import EmailService


class ClientService:
    """Client management service"""

    @staticmethod
    def create_client(
        db: Session, 
        ca_user: User,
        client_data: ClientCreate
    ) -> Tuple[ClientMaster, str]:
        """Create a new client for a CA"""
        # Generate username from email
        username = client_data.email.split('@')[0]
        
        # Check if username exists
        existing = db.query(ClientMaster).filter(
            or_(
                ClientMaster.email == client_data.email,
                ClientMaster.username == username
            )
        ).first()
        
        if existing:
            raise ValueError("Client with this email already exists")
        
        # Generate random password
        import secrets
        import string
        password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
        hashed_password = get_password_hash(password)
        
        # Create client
        db_client = ClientMaster(
            user_id=ca_user.id,
            username=username,
            name=client_data.name,
            email=client_data.email,
            phone=client_data.phone,
            hashed_password=hashed_password,
            client_type=client_data.client_type,
            pan_number=client_data.pan_number,
            aadhaar_number=client_data.aadhaar_number,
            address=client_data.address,
            business_name=client_data.business_name,
            gst_number=client_data.gst_number,
            dob=client_data.dob,
            status=ClientStatus.PENDING,
            is_verified=False
        )
        
        db.add(db_client)
        db.commit()
        db.refresh(db_client)
        
        # Also create a user account for the client
        client_user = User(
            username=username,
            name=client_data.name,
            email=client_data.email,
            phone=client_data.phone,
            hashed_password=hashed_password,
            role=UserRole.CLIENT,
            is_active=True,
            is_verified=False
        )
        
        db.add(client_user)
        db.commit()
        
        return db_client, password

    @staticmethod
    def get_client(db: Session, client_id: int, ca_user_id: int) -> Optional[ClientMaster]:
        """Get a client by ID for a specific CA"""
        return db.query(ClientMaster).filter(
            ClientMaster.id == client_id,
            ClientMaster.user_id == ca_user_id
        ).first()

    @staticmethod
    def get_clients(
        db: Session, 
        ca_user_id: int,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        status: Optional[ClientStatus] = None
    ) -> List[ClientMaster]:
        """Get all clients for a CA with filters"""
        query = db.query(ClientMaster).filter(ClientMaster.user_id == ca_user_id)
        
        if search:
            query = query.filter(
                or_(
                    ClientMaster.name.ilike(f"%{search}%"),
                    ClientMaster.email.ilike(f"%{search}%"),
                    ClientMaster.phone.ilike(f"%{search}%"),
                    ClientMaster.pan_number.ilike(f"%{search}%"),
                    ClientMaster.business_name.ilike(f"%{search}%")
                )
            )
        
        if status:
            query = query.filter(ClientMaster.status == status)
        
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def update_client(
        db: Session,
        client_id: int,
        ca_user_id: int,
        client_data: ClientUpdate
    ) -> Optional[ClientMaster]:
        """Update a client"""
        db_client = ClientService.get_client(db, client_id, ca_user_id)
        if not db_client:
            return None
        
        update_data = client_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_client, key, value)
        
        db.commit()
        db.refresh(db_client)
        return db_client

    @staticmethod
    def update_client_status(
        db: Session,
        client_id: int,
        ca_user_id: int,
        status: ClientStatus
    ) -> Optional[ClientMaster]:
        """Update client status"""
        db_client = ClientService.get_client(db, client_id, ca_user_id)
        if not db_client:
            return None
        
        db_client.status = status
        db.commit()
        db.refresh(db_client)
        return db_client

    @staticmethod
    def delete_client(
        db: Session,
        client_id: int,
        ca_user_id: int
    ) -> bool:
        """Delete a client"""
        db_client = ClientService.get_client(db, client_id, ca_user_id)
        if not db_client:
            return False
        
        db.delete(db_client)
        db.commit()
        return True

    @staticmethod
    def resend_credentials(
        db: Session,
        client_id: int,
        ca_user_id: int
    ) -> Tuple[Optional[ClientMaster], Optional[str]]:
        """Resend client credentials"""
        db_client = ClientService.get_client(db, client_id, ca_user_id)
        if not db_client:
            return None, None
        
        # Generate new password
        import secrets
        import string
        new_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
        
        db_client.hashed_password = get_password_hash(new_password)
        db.commit()
        db.refresh(db_client)
        
        return db_client, new_password