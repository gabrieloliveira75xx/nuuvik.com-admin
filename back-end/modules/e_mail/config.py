"""
Configurações do módulo de e-mail
"""

import os
from typing import Optional
from pydantic import BaseModel, EmailStr


class EmailConfig(BaseModel):
    """Configurações para envio de e-mails"""
    
    # Configurações SMTP
    smtp_host: str = "smtp-relay.brevo.com"
    smtp_port: int = 587
    smtp_secure: bool = False
    smtp_user: str = "97163b001@smtp-brevo.com"
    smtp_password: str = "S9VkqTJYrZAbs3CQ"
    
    # Configurações do remetente
    mail_from: str = "Blog <no-reply@script4.store>"
    mail_from_name: str = "Nuuvik"
    mail_from_email: str = "no-reply@script4.store"
    
    # Configurações gerais
    debug: bool = False
    timeout: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instância global da configuração
email_config = EmailConfig(
    smtp_host=os.getenv("GHOST_SMTP_HOST", "smtp-relay.brevo.com"),
    smtp_port=int(os.getenv("GHOST_SMTP_PORT", "587")),
    smtp_secure=os.getenv("GHOST_SMTP_SECURE", "false").lower() == "true",
    smtp_user=os.getenv("GHOST_SMTP_USER", "97163b001@smtp-brevo.com"),
    smtp_password=os.getenv("GHOST_SMTP_PASS", "S9VkqTJYrZAbs3CQ"),
    mail_from=os.getenv("GHOST_MAIL_FROM", "Blog <no-reply@script4.store>"),
    mail_from_name=os.getenv("MAIL_FROM_NAME", "Nuuvik"),
    mail_from_email=os.getenv("MAIL_FROM_EMAIL", "no-reply@script4.store"),
    debug=os.getenv("EMAIL_DEBUG", "false").lower() == "true",
    timeout=int(os.getenv("EMAIL_TIMEOUT", "30"))
)
