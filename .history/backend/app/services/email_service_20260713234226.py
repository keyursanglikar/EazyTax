import logging
from typing import Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content, Personalization
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Email service using SendGrid - Each CA can send from their own email"""

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_content: str,
        from_email: str = None,
        from_name: str = None,
        reply_to: str = None
    ) -> bool:
        """Send email using SendGrid API"""
        try:
            # Use system email if CA email not provided
            if not from_email:
                from_email = settings.SENDGRID_FROM_EMAIL
            
            if not from_name:
                from_name = settings.SENDGRID_FROM_NAME
            
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            
            # Create email
            mail = Mail(
                from_email=Email(from_email, from_name),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            # Add reply-to if provided
            if reply_to:
                mail.reply_to = Email(reply_to)
            
            # Send
            response = sg.send(mail)
            
            if response.status_code in [200, 201, 202]:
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
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to {system_name}</title>
    <style>
        body {{ font-family: Arial, Helvetica, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f5f7fa; }}
        .container {{ background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #1B2A4A 0%, #2c4a7c 100%); padding: 30px 20px; color: white; text-align: center; }}
        .header h1 {{ margin: 0; font-size: 24px; }}
        .content {{ padding: 30px; }}
        .credentials {{ background-color: #f5f7fa; padding: 20px; border-radius: 8px; margin: 20px 0; border: 1px solid #e5e7eb; }}
        .credential-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #e5e7eb; }}
        .credential-row:last-child {{ border-bottom: none; }}
        .label {{ font-weight: bold; color: #4b5563; }}
        .value {{ color: #1f2937; font-family: monospace; background: #e5e7eb; padding: 2px 8px; border-radius: 4px; }}
        .button {{ background-color: #1B2A4A; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; display: inline-block; font-weight: bold; }}
        .button:hover {{ background-color: #2c4a7c; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; font-size: 14px; color: #6b7280; text-align: center; }}
        .warning {{ background-color: #fef3c7; padding: 15px; border-radius: 6px; margin: 20px 0; color: #92400e; border-left: 4px solid #f59e0b; }}
        .contact-info {{ background-color: #f0fdf4; padding: 15px; border-radius: 6px; margin: 20px 0; border-left: 4px solid #22c55e; }}
        ul {{ padding-left: 20px; }}
        li {{ margin: 8px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏛️ {system_name}</h1>
            <p style="margin: 5px 0 0; opacity: 0.9;">Welcome to the Platform</p>
        </div>
        
        <div class="content">
            <p>Dear <strong>{name}</strong>,</p>
            
            <p>Welcome to <strong>{system_name}</strong>!</p>
            
            <p>Your account has been created by <strong>{ca_name}</strong>. Please find your login credentials below:</p>
            
            <div class="credentials">
                <h3 style="margin-top: 0; color: #1B2A4A;">🔑 Login Credentials</h3>
                <div class="credential-row">
                    <span class="label">📧 Email</span>
                    <span class="value">{to_email}</span>
                </div>
                <div class="credential-row">
                    <span class="label">👤 Username</span>
                    <span class="value">{username}</span>
                </div>
                <div class="credential-row">
                    <span class="label">🔒 Password</span>
                    <span class="value">{password}</span>
                </div>
            </div>
            
            <div style="text-align: center; margin: 25px 0;">
                <a href="{login_url}" class="button">🔗 Login Now</a>
            </div>
            
            <div class="warning">
                ⚠️ <strong>IMPORTANT:</strong> Please login and change your password immediately for security purposes.
            </div>
            
            <div class="contact-info">
                <p style="margin: 0 0 10px; font-weight: bold;">📞 For any queries, please contact your CA:</p>
                <ul style="margin: 0;">
                    <li><strong>Name:</strong> {ca_name}</li>
                    <li><strong>Email:</strong> {ca_email}</li>
                    {f'<li><strong>Phone:</strong> {ca_phone}</li>' if ca_phone else ''}
                </ul>
            </div>
            
            <div class="footer">
                <p>Best regards,<br><strong>{ca_name}</strong></p>
                <p style="font-size: 12px; color: #9ca3af; margin-top: 10px;">
                    This is an automated message. Please do not reply to this email.
                </p>
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        # Send email using CA's email as sender
        return await EmailService.send_email(
            to_email=to_email,
            subject=f"Welcome to {system_name} - Your Login Credentials",
            html_content=html_body,
            from_email=ca_email,
            from_name=ca_name,
            reply_to=ca_email
        )

    @staticmethod
    async def send_test_email(
        to_email: str,
        subject: str = "Test Email from CA Firm Management",
        message: str = "This is a test email from the CA Firm Management System."
    ) -> bool:
        """Send a test email to verify SendGrid configuration"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #1B2A4A; padding: 20px; color: white; text-align: center; border-radius: 8px 8px 0 0; }}
        .content {{ padding: 20px; background: #ffffff; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 8px 8px; }}
        .success {{ background-color: #f0fdf4; padding: 15px; border-radius: 6px; border-left: 4px solid #22c55e; }}
    </style>
</head>
<body>
    <div class="header">
        <h2 style="margin: 0;">📧 Test Email</h2>
    </div>
    <div class="content">
        <div class="success">
            <p style="margin: 0; font-weight: bold;">✅ Email Configuration is Working!</p>
        </div>
        <p>{message}</p>
        <p style="color: #6b7280; font-size: 14px;">This is a test email from the CA Firm Management System.</p>
        <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 20px 0;">
        <p style="font-size: 12px; color: #9ca3af;">Sent at: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
</body>
</html>
        """
        
        return await EmailService.send_email(
            to_email=to_email,
            subject=subject,
            html_content=html_body,
            from_email=settings.SENDGRID_FROM_EMAIL,
            from_name=settings.SENDGRID_FROM_NAME
        )