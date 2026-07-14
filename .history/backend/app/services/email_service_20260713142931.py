import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Email service for sending notifications"""

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> bool:
        """Send an email"""
        try:
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                logger.warning("SMTP credentials not configured. Email not sent.")
                return False

            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = settings.SMTP_USER
            msg['To'] = to_email

            # Plain text body
            part1 = MIMEText(body, 'plain')
            msg.attach(part1)

            # HTML body
            if html_body:
                part2 = MIMEText(html_body, 'html')
                msg.attach(part2)

            # Send email
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)

            logger.info(f"Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False

    @staticmethod
    async def send_client_credentials(
        email: str,
        name: str,
        username: str,
        password: str
    ) -> bool:
        """Send client login credentials"""
        subject = "Welcome to CA Firm Management System"
        
        body = f"""
        Dear {name},

        Welcome to CA Firm Management System!

        Your account has been created. Please find your login credentials below:

        Email: {email}
        Username: {username}
        Password: {password}

        Please login and change your password immediately for security purposes.

        Login URL: {settings.FRONTEND_URL}/login

        If you have any questions, please contact your CA.

        Best regards,
        CA Firm Management Team
        """

        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #1B2A4A;">Welcome to CA Firm Management System</h2>
            <p>Dear {name},</p>
            <p>Welcome to CA Firm Management System!</p>
            <p>Your account has been created. Please find your login credentials below:</p>
            <div style="background-color: #f5f7fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Email:</strong> {email}</p>
                <p><strong>Username:</strong> {username}</p>
                <p><strong>Password:</strong> <span style="background-color: #e5e7eb; padding: 2px 8px; border-radius: 4px;">{password}</span></p>
            </div>
            <p>Please login and change your password immediately for security purposes.</p>
            <p><a href="{settings.FRONTEND_URL}/login" style="background-color: #1B2A4A; color: white; padding: 10px 20px; text-decoration: none; border-radius: 6px; display: inline-block;">Login Now</a></p>
            <p>If you have any questions, please contact your CA.</p>
            <p style="color: #6b7280; font-size: 14px;">Best regards,<br>CA Firm Management Team</p>
        </div>
        """

        return await EmailService.send_email(email, subject, body, html_body)

    @staticmethod
    async def send_ca_credentials(
        email: str,
        name: str,
        username: str,
        password: str
    ) -> bool:
        """Send CA login credentials (sent by Super Admin)"""
        subject = "Your CA Account has been Created"
        
        body = f"""
        Dear {name},

        Your CA account has been created in the CA Firm Management System.

        Please find your login credentials below:

        Email: {email}
        Username: {username}
        Password: {password}

        Login URL: {settings.FRONTEND_URL}/login

        Please login and change your password immediately.

        Best regards,
        CA Firm Management Team
        """

        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #1B2A4A;">Your CA Account has been Created</h2>
            <p>Dear {name},</p>
            <p>Your CA account has been created in the CA Firm Management System.</p>
            <div style="background-color: #f5f7fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Email:</strong> {email}</p>
                <p><strong>Username:</strong> {username}</p>
                <p><strong>Password:</strong> <span style="background-color: #e5e7eb; padding: 2px 8px; border-radius: 4px;">{password}</span></p>
            </div>
            <p><a href="{settings.FRONTEND_URL}/login" style="background-color: #1B2A4A; color: white; padding: 10px 20px; text-decoration: none; border-radius: 6px; display: inline-block;">Login Now</a></p>
            <p style="color: #6b7280; font-size: 14px;">Best regards,<br>CA Firm Management Team</p>
        </div>
        """

        return await EmailService.send_email(email, subject, body, html_body)