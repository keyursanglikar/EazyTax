import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging
import os
from pathlib import Path
import jinja2

from app.core.config import settings

logger = logging.getLogger(__name__)

# Setup Jinja2 template engine
template_dir = Path(__file__).parent.parent / "templates" / "email"
if template_dir.exists():
    template_loader = jinja2.FileSystemLoader(template_dir)
    template_env = jinja2.Environment(loader=template_loader, autoescape=True)
else:
    template_env = None


class EmailService:
    """Production email service with global SMTP configuration"""

    @staticmethod
    def get_smtp_connection():
        """Get SMTP connection with global settings"""
        if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            logger.warning("⚠️ SMTP credentials not configured in .env file")
            return None
        
        try:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            return server
        except Exception as e:
            logger.error(f"❌ SMTP connection failed: {str(e)}")
            return None

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        from_name: str = "CA Firm Management"
    ) -> bool:
        """Send email using global SMTP configuration"""
        try:
            # Log email attempt
            logger.info(f"📧 Attempting to send email to: {to_email}")
            logger.info(f"   Subject: {subject}")
            
            # Check if SMTP is configured
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                logger.warning("⚠️ SMTP credentials not configured. Email will be logged only.")
                logger.info(f"📧 Email would be sent to: {to_email}")
                logger.info(f"   Body: {body[:200]}...")
                
                # In development, save email to file
                if settings.ENVIRONMENT == "development":
                    EmailService.save_email_to_file(to_email, subject, body, html_body)
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{from_name} <{settings.SMTP_USER}>"
            msg['To'] = to_email
            msg['Reply-To'] = settings.SMTP_USER

            # Plain text body
            part1 = MIMEText(body, 'plain')
            msg.attach(part1)

            # HTML body
            if html_body:
                part2 = MIMEText(html_body, 'html')
                msg.attach(part2)

            # Send email using global SMTP
            server = EmailService.get_smtp_connection()
            if not server:
                logger.error("❌ Failed to connect to SMTP server")
                return False
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"✅ Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to send email: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Save failed email to file for debugging
            EmailService.save_email_to_file(to_email, subject, body, html_body, error=str(e))
            return False

    @staticmethod
    def save_email_to_file(to_email: str, subject: str, body: str, html_body: Optional[str] = None, error: str = None):
        """Save email to file for debugging (development only)"""
        try:
            email_dir = Path("emails_debug")
            email_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = email_dir / f"email_{timestamp}_{to_email.replace('@', '_')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"TO: {to_email}\n")
                f.write(f"SUBJECT: {subject}\n")
                f.write(f"FROM: {settings.SMTP_USER}\n")
                if error:
                    f.write(f"ERROR: {error}\n")
                f.write("\n" + "="*60 + "\n\n")
                f.write(body)
                if html_body:
                    f.write("\n\n" + "="*60 + "\n")
                    f.write("HTML BODY:\n")
                    f.write(html_body)
            
            logger.info(f"📧 Email saved to: {filename}")
        except Exception as e:
            logger.error(f"❌ Failed to save email: {str(e)}")

    @staticmethod
    async def send_client_credentials(
        email: str,
        name: str,
        username: str,
        password: str,
        ca_name: str = "CA Firm",
        ca_email: str = None
    ) -> bool:
        """Send client login credentials with login link"""
        login_url = f"{settings.FRONTEND_URL}/login"
        system_name = settings.SYSTEM_NAME or "CA Firm Management"
        
        subject = f"Welcome to {system_name} - Your Login Credentials"
        
        body = f"""
Dear {name},

Welcome to {system_name}!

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

If you have any questions, please contact your CA at {ca_email or settings.SUPPORT_EMAIL}.

Best regards,
{ca_name}
{system_name} Team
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
        
        <p>If you have any questions, please contact your CA at <strong>{ca_email or settings.SUPPORT_EMAIL}</strong>.</p>
        
        <div class="footer">
            <p>Best regards,<br><strong>{ca_name}</strong><br>{system_name} Team</p>
        </div>
    </div>
</body>
</html>
        """

        return await EmailService.send_email(email, subject, body, html_body, from_name=system_name)