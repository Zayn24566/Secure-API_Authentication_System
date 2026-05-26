import os
from datetime import timedelta


class Config:
    # --- Database ---
    SQLALCHEMY_DATABASE_URI        = os.getenv("DATABASE_URL", "sqlite:///auth.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- JWT ---
    JWT_SECRET_KEY             = os.getenv("JWT_SECRET_KEY", "change-this-super-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES   = timedelta(minutes=15)
    JWT_REFRESH_TOKEN_EXPIRES  = timedelta(days=30)
    JWT_BLOCKLIST_ENABLED      = True
    JWT_BLOCKLIST_TOKEN_CHECKS = ["access", "refresh"]

    # --- Email (Flask-Mail) ---
    MAIL_SERVER         = os.getenv("MAIL_SERVER",         "smtp.gmail.com")
    MAIL_PORT           = int(os.getenv("MAIL_PORT",       587))
    MAIL_USE_TLS        = True   # FIX 5: removed the duplicate below
    MAIL_USE_SSL        = False
    MAIL_USERNAME       = os.getenv("MAIL_USERNAME",       "your-email@gmail.com")
    MAIL_PASSWORD       = os.getenv("MAIL_PASSWORD",       "your-app-password")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "your-email@gmail.com")

    # --- Password Reset ---
    RESET_TOKEN_EXPIRES = int(os.getenv("RESET_TOKEN_EXPIRES", 3600))   # 1 hour

    # --- OTP ---
    OTP_EXPIRES_SECONDS = int(os.getenv("OTP_EXPIRES_SECONDS", 300))    # 5 minutes
