# Update the import
from app.services.email_service import EmailService

# In the create_client function, update the email sending:
if client_data.send_credentials:
    email_sent = await EmailService.send_client_credentials(
        to_email=client.email,
        name=client.name,
        username=client.username,
        password=password,
        ca_email=current_user.email,
        ca_name=current_user.name or "CA Firm",
        ca_phone=current_user.phone
    )
    
    if email_sent:
        logger.info(f"✅ Credentials sent to {client.email} via Mailgun")
    else:
        logger.warning(f"⚠️ Failed to send credentials to {client.email}")