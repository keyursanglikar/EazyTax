import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging
import os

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
            # Log email attempt
            logger.info(f"📧 Attempting to send email to: {to_email}")
            logger.info(f"   Subject: {subject}")
            
            # Check if SMTP is configured
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                logger.warning("⚠️ SMTP credentials not configured. Email will be logged only.")
                logger.info(f"📧 Email would be sent to: {to_email}")
                logger.info(f"   Body: {body[:200]}...")
                return False

            # Create message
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
            logger.info(f"📤 Connecting to SMTP server: {settings.SMTP_HOST}:{settings.SMTP_PORT}")
            
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                logger.info("🔐 TLS started")
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                logger.info("✅ SMTP login successful")
                server.send_message(msg)
                logger.info(f"✅ Email sent successfully to {to_email}")
                return True

        except Exception as e:
            logger.error(f"❌ Failed to send email: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # For development, log the email content
            logger.info(f"📧 Email would be sent to: {to_email}")
            logger.info(f"   Subject: {subject}")
            logger.info(f"   Body: {body[:500]}...")
            return False

    @staticmethod
    async def send_client_credentials(
        email: str,
        name: str,
        username: str,
        password: str,
        ca_name: str = "CA Firm"
    ) -> bool:
        """Send client login credentials with login link"""
        login_url = f"{settings.FRONTEND_URL}/login"
        
        subject = "Welcome to CA Firm Management System - Your Login Credentials"
        
        body = f"""
Dear {name},

Welcome to CA Firm Management System!

Your account has been created by {ca_name}. Please find your login credentials below:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔑 LOGIN CREDENTIALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Email    : {email}
  Username : {username}
  Password : {password}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔗 Login Link: {login_url}

⚠️  IMPORTANT: Please login and change your password immediately for security purposes.

After login, you will be able to:
• Upload required documents
• Track your case status
• View invoices and payments
• Communicate with your CA

If you have any questions, please contact your CA.

Best regards,
{ca_name}
CA Firm Management Team
        """

        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #1B2A4A; padding: 20px; color: white; text-align: center; border-radius: 8px 8px 0 0; }}
        .content {{ padding: 20px; background: #ffffff; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 8px 8px; }}
        .credentials {{ background-color: #f5f7fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .credential-item {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e5e7eb; }}
        .label {{ font-weight: bold; color: #4b5563; }}
        .value {{ color: #1f2937; font-family: monospace; background: #e5e7eb; padding: 2px 8px; border-radius: 4px; }}
        .button {{ background-color: #1B2A4A; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; font-size: 14px; color: #6b7280; }}
        .warning {{ background-color: #fef3c7; padding: 12px; border-radius: 6px; margin: 20px 0; color: #92400e; border-left: 4px solid #f59e0b; }}
        .features {{ background-color: #f0fdf4; padding: 12px 16px; border-radius: 6px; margin: 16px 0; }}
        .features li {{ margin: 6px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h2 style="margin: 0;">Welcome to CA Firm Management System</h2>
    </div>
    <div class="content">
        <p>Dear <strong>{name}</strong>,</p>
        <p>Welcome to CA Firm Management System!</p>
        <p>Your account has been created by <strong>{ca_name}</strong>. Please find your login credentials below:</p>
        
        <div class="credentials">
            <h3 style="margin-top: 0; color: #1B2A4A;">🔑 Login Credentials</h3>
            <div class="credential-item">
                <span class="label">📧 Email</span>
                <span class="value">{email}</span>
            </div>
            <div class="credential-item">
                <span class="label">👤 Username</span>
                <span class="value">{username}</span>
            </div>
            <div class="credential-item" style="border-bottom: none;">
                <span class="label">🔒 Password</span>
                <span class="value">{password}</span>
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="{login_url}" class="button">🔗 Login Now</a>
        </div>
        
        <div class="warning">
            ⚠️ <strong>IMPORTANT:</strong> Please login and change your password immediately for security purposes.
        </div>
        
        <div class="features">
            <p style="margin-top: 0; font-weight: bold;">After login, you will be able to:</p>
            <ul>
                <li>📄 Upload required documents</li>
                <li>📊 Track your case status</li>
                <li>💰 View invoices and payments</li>
                <li>💬 Communicate with your CA</li>
            </ul>
        </div>
        
        <p>If you have any questions, please contact your CA.</p>
        
        <div class="footer">
            <p>Best regards,<br><strong>{ca_name}</strong><br>CA Firm Management Team</p>
        </div>
    </div>
</body>
</html>
        """

        return await EmailService.send_email(email, subject, body, html_body)

    @staticmethod
    async def send_client_login_notification(
        client_email: str,
        client_name: str,
        ca_email: str,
        ca_name: str,
        login_time: str
    ) -> bool:
        """Send notification to CA when client logs in"""
        subject = f"🔔 Client Login Alert: {client_name} has logged in"
        
        body = f"""
Dear {ca_name},

This is to notify you that your client has logged into the CA Firm Management System.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔔 CLIENT LOGIN NOTIFICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Client Name  : {client_name}
  Client Email : {client_email}
  Login Time   : {login_time}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

You can view client details and documents in your dashboard.

Best regards,
CA Firm Management System
        """

        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #1B2A4A; padding: 20px; color: white; text-align: center; border-radius: 8px 8px 0 0; }}
        .content {{ padding: 20px; background: #ffffff; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 8px 8px; }}
        .notification {{ background-color: #dbeafe; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #1B2A4A; }}
        .detail {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e5e7eb; }}
        .label {{ font-weight: bold; color: #4b5563; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; font-size: 14px; color: #6b7280; }}
    </style>
</head>
<body>
    <div class="header">
        <h2 style="margin: 0;">🔔 Client Login Notification</h2>
    </div>
    <div class="content">
        <p>Dear <strong>{ca_name}</strong>,</p>
        <p>This is to notify you that your client has logged into the CA Firm Management System.</p>
        
        <div class="notification">
            <h3 style="margin-top: 0; color: #1B2A4A;">Client Details</h3>
            <div class="detail">
                <span class="label">👤 Client Name</span>
                <span>{client_name}</span>
            </div>
            <div class="detail">
                <span class="label">📧 Client Email</span>
                <span>{client_email}</span>
            </div>
            <div class="detail" style="border-bottom: none;">
                <span class="label">🕐 Login Time</span>
                <span>{login_time}</span>
            </div>
        </div>
        
        <p>You can view client details and documents in your dashboard.</p>
        
        <div class="footer">
            <p>Best regards,<br>CA Firm Management System</p>
        </div>
    </div>
</body>
</html>
        """

        return await EmailService.send_email(ca_email, subject, body, html_body)