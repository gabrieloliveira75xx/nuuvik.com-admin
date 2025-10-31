"""
Schemas para o módulo de e-mail
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field


class EmailRequest(BaseModel):
    """Schema para requisição de envio de e-mail"""
    to: List[EmailStr] = Field(..., description="Lista de destinatários")
    subject: str = Field(..., description="Assunto do e-mail")
    html_content: str = Field(..., description="Conteúdo HTML do e-mail")
    text_content: Optional[str] = Field(None, description="Conteúdo em texto simples")
    cc: Optional[List[EmailStr]] = Field(None, description="Lista de cópia")
    bcc: Optional[List[EmailStr]] = Field(None, description="Lista de cópia oculta")


class ResetPasswordEmailRequest(BaseModel):
    """Schema para e-mail de redefinição de senha"""
    user_email: EmailStr = Field(..., description="E-mail do usuário")
    user_name: str = Field(..., description="Nome do usuário")
    reset_token: str = Field(..., description="Token de redefinição")
    reset_url: str = Field(..., description="URL completa para redefinição")


class EmailResponse(BaseModel):
    """Schema para resposta de envio de e-mail"""
    success: bool = Field(..., description="Indica se o e-mail foi enviado com sucesso")
    message: str = Field(..., description="Mensagem de status")
    recipients: Optional[List[str]] = Field(None, description="Lista de destinatários")


class EmailAttachment(BaseModel):
    """Schema para anexos de e-mail"""
    filename: str = Field(..., description="Nome do arquivo")
    content: str = Field(..., description="Conteúdo do arquivo (base64)")
    content_type: str = Field(default="application/octet-stream", description="Tipo de conteúdo")


class EmailWithAttachmentsRequest(EmailRequest):
    """Schema para e-mail com anexos"""
    attachments: Optional[List[EmailAttachment]] = Field(None, description="Lista de anexos")
