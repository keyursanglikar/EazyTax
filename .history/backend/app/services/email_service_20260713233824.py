import os
import logging
from typing import Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content, Personalization
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Email service using SendGrid - Each CA can send from their own email"""

    @staticmethod
    async def send_email_with_sendgrid(
        to_email: str,
        subject: str,
        html_content: str,
        from_email: str,
        from_name: str = "CA Firm"
    ) -> bool:
        """Send email using SendGrid API"""
        try:
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            
            # Create email
            mail = Mail(
                from_email=Email(from_email, from_name),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            # Send
            response = sg.send(mail)
            
            if response.status_code in [200, 202]:
                logger.info(f"✅ Email sent to {to_email} from {from_email}")
                return True
            else:
                logger.error(f"❌ SendGrid error: {response.status_code} - {response.body}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to send email: {str(e)}")
            return False

    @staticmethod
    async def send_client_credentials(
        to_email: str,
        name: str,
        username: str,
        password: str,
        ca_email: str,
        ca_name: str = "CA Firm",
        ca_phone: str = None
    ) -> bool:
        """Send client credentials from CA's email address"""
        
        login_url = f"{settings.FRONTEND_URL}/login"
        system_name = settings.SYSTEM_NAME or "CA Firm Management"
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #1B2A4A; padding: 20px; color: white; text-align: center; border-radius: 8px 8px 0 0; }}
        .content {{ padding: 20px; background: #ffffff; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 8px 8px; }}
        .credentials {{ background-color: #f5f7fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .button {{ background-color: #1B2A4A; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; font-size: 14px; color: #6b7280; }}
    </style>
</head>
<body>
    <div class="header">
        <h2 style="margin: 0;">Welcome to {system_name}</h2>
    </div>
    <div class="content">
        <p>Dear <strong>{name}</strong>,</p>
        <p>Welcome to {system_name}!</p>
        <p>Your account has been created by <strong>{ca_name}</strong>. Please find your login credentials below:</p>
        
        <div class="credentials">
            <h3 style="margin-top: 0; color: #1B2A4A;">🔑 Login Credentials</h3>
            <p><strong>📧 Email:</strong> {to_email}</p>
            <p><strong>👤 Username:</strong> {username}</p>
            <p><strong>🔒 Password:</strong> <span style="background: #e5e7eb; padding: 2px 8px; border-radius: 4px;">{password}</span></p>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="{login_url}" class="button">🔗 Login Now</a>
        </div>
        
        <p>If you have any questions, please contact your CA:</p>
        <ul>
            <li><strong>Name:</strong> {ca_name}</li>
            <li><strong>Email:</strong> {ca_email}</li>
            {f'<li><strong>Phone:</strong> {ca_phone}</li>' if ca_phone else ''}
        </ul>
        
        <div class="footer">
            <p>Best regards,<br><strong>{ca_name}</strong></p>
        </div>
    </div>
</body>
</html>
        """
        
        return await EmailService.send_email_with_sendgrid(
            to_email=to_email,
            subject=f"Welcome to {system_name} - Your Login Credentials",
            html_content=html_body,
            from_email=ca_email,
            from_name=ca_name
        )