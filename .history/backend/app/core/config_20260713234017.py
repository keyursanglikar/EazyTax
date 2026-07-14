from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings"""
    
    # ============================================
    # DATABASE CONFIGURATION
    # ============================================
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/ca_firm_db")
    
    # ============================================
    # JWT SECURITY
    # ============================================
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-this-in-production-123456789")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # ============================================
    # SUPER ADMIN CREDENTIALS
    # ============================================
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@cafirm.com")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@123")
    
    # ============================================
    # SENDGRID EMAIL CONFIGURATION
    # This is used for ALL emails sent by the system
    # ============================================
    SENDGRID_API_KEY: str = os.getenv("SENDGRID_API_KEY", "")
    SENDGRID_FROM_EMAIL: str = os.getenv("SENDGRID_FROM_EMAIL", "")  # Verified sender email in SendGrid
    SENDGRID_FROM_NAME: str = os.getenv("SENDGRID_FROM_NAME", "CA Firm Management")
    
    # ============================================
    # SYSTEM SETTINGS
    # ============================================
    SYSTEM_NAME: str = os.getenv("SYSTEM_NAME", "CA Firm Management")
    SUPPORT_EMAIL: str = os.getenv("SUPPORT_EMAIL", "support@cafirm.com")
    
    # ============================================
    # FRONTEND URL
    # ============================================
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    
    # ============================================
    # ENVIRONMENT
    # ============================================
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"


settings = Settings()