from typing import Optional
import logging
from app.services.mailgun_service import MailgunService
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Email service using Mailgun"""

    @staticmethod
    async def send_client_credentials(
        to_email: str,
        name: str,
        username: str,
        password: str,
        ca_email: str,
        ca_name: str = "CA Firm",
        ca_phone: Optional[str] = None
    ) -> bool:
        """
        Send client credentials from CA's email address via Mailgun
        
        Note: ca_email must be authorized in Mailgun
        """
        # Use Mailgun service
        return await MailgunService.send_client_credentials(
            to_email=to_email,
            name=name,
            username=username,
            password=password,
            ca_email=ca_email,
            ca_name=ca_name,
            ca_phone=ca_phone
        )

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_content: str,
        from_email: Optional[str] = None,
        from_name: str = "CA Firm"
    ) -> bool:
        """Send email using Mailgun"""
        return await MailgunService.send_email(
            to_email=to_email,
            subject=subject,
            html_content=html_content,
            from_email=from_email,
            from_name=from_name
        )