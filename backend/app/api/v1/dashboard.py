from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any, List, Dict
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.dependencies import get_current_ca, get_current_super_admin
from app.models.user import User
from app.models.client import ClientMaster, ClientStatus, FeeStatus
from app.models.document import Document, DocumentStatus
from pydantic import BaseModel

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


class DashboardStats(BaseModel):
    total_clients: int
    active_clients: int
    pending_clients: int
    total_documents: int
    pending_documents: int
    total_revenue: float
    pending_payments: float
    recent_activities: List[Dict]


@router.get("/ca", response_model=DashboardStats)
async def get_ca_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Get CA dashboard statistics"""
    
    # Get all clients for this CA
    clients = db.query(ClientMaster).filter(ClientMaster.user_id == current_user.id).all()
    
    total_clients = len(clients)
    active_clients = len([c for c in clients if c.status == ClientStatus.ACTIVE])
    pending_clients = len([c for c in clients if c.status == ClientStatus.PENDING])
    
    # Get documents for CA's clients
    client_ids = [c.id for c in clients]
    documents = db.query(Document).filter(Document.client_id.in_(client_ids)).all() if client_ids else []
    
    total_documents = len(documents)
    pending_documents = len([d for d in documents if d.status in [DocumentStatus.PENDING_UPLOAD, DocumentStatus.UPLOADED]])
    
    # Calculate revenue
    total_revenue = sum(float(c.total_fee) for c in clients)
    pending_payments = sum(float(c.pending_fee) for c in clients)
    
    # Recent activities (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_activities = []
    
    # Client creation activities
    new_clients = [c for c in clients if c.created_at >= seven_days_ago]
    for client in new_clients[:5]:
        recent_activities.append({
            "type": "client_created",
            "title": f"New client added: {client.name}",
            "time": client.created_at.isoformat(),
            "status": "completed"
        })
    
    # Document upload activities
    recent_docs = [d for d in documents if d.uploaded_at >= seven_days_ago and d.uploaded_at is not None]
    for doc in recent_docs[:5]:
        recent_activities.append({
            "type": "document_uploaded",
            "title": f"Document uploaded: {doc.file_title}",
            "time": doc.uploaded_at.isoformat(),
            "status": "completed"
        })
    
    # Sort by time (newest first)
    recent_activities.sort(key=lambda x: x["time"], reverse=True)
    recent_activities = recent_activities[:10]
    
    return {
        "total_clients": total_clients,
        "active_clients": active_clients,
        "pending_clients": pending_clients,
        "total_documents": total_documents,
        "pending_documents": pending_documents,
        "total_revenue": total_revenue,
        "pending_payments": pending_payments,
        "recent_activities": recent_activities
    }


@router.get("/super-admin")
async def get_super_admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_admin)
) -> Any:
    """Get Super Admin dashboard statistics"""
    
    total_cas = db.query(User).filter(User.role == "CA").count()
    active_cas = db.query(User).filter(User.role == "CA", User.is_active == True).count()
    
    total_clients = db.query(ClientMaster).count()
    active_clients = db.query(ClientMaster).filter(ClientMaster.status == ClientStatus.ACTIVE).count()
    pending_clients = db.query(ClientMaster).filter(ClientMaster.status == ClientStatus.PENDING).count()
    
    total_documents = db.query(Document).count()
    pending_documents = db.query(Document).filter(
        Document.status.in_([DocumentStatus.PENDING_UPLOAD, DocumentStatus.UPLOADED])
    ).count()
    
    return {
        "total_cas": total_cas,
        "active_cas": active_cas,
        "total_clients": total_clients,
        "active_clients": active_clients,
        "pending_clients": pending_clients,
        "total_documents": total_documents,
        "pending_documents": pending_documents
    }