"""
Templates de e-mail
"""

from .welcome import WelcomeEmailTemplate
from .reset_password import ResetPasswordEmailTemplate

__all__ = [
    "WelcomeEmailTemplate",
    "ResetPasswordEmailTemplate"
]
