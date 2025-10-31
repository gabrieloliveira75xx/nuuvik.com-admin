"""
Módulo de E-mail - Nuuvik
Responsável pelo envio de e-mails transacionais
"""

from .config import EmailConfig
from .service import EmailService, email_service
from .templates.welcome import WelcomeEmailTemplate
from .templates.reset_password import ResetPasswordEmailTemplate

__all__ = [
    "EmailConfig",
    "EmailService",
    "email_service",
    "WelcomeEmailTemplate",
    "ResetPasswordEmailTemplate"
]
