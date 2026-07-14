from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.models.user import User


class NotificationService:
    """Notification service for creating and managing notifications"""

    @staticmethod
    def create_notification(
        db: Session,
        user_id: int,
        type: str,
        message: str,
        data: dict = None
    ) -> Notification:
        """Create a new notification"""
        notification = Notification(
            user_id=user_id,
            type=type,
            message=message,
            data=data or {}
        )
        
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def create_client_login_notification(
        db: Session,
        ca_user_id: int,
        client_name: str,
        client_email: str
    ) -> Notification:
        """Create notification for CA when client logs in"""
        message = f"Client {client_name} has logged in"
        data = {
            "client_name": client_name,
            "client_email": client_email,
            "login_time": datetime.utcnow().isoformat()
        }
        return NotificationService.create_notification(
            db,
            ca_user_id,
            "login",
            message,
            data
        )