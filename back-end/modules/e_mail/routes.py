"""
Rotas para o módulo de e-mail
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging

from .schemas import (
    EmailRequest,
    ResetPasswordEmailRequest,
    EmailResponse,
    EmailWithAttachmentsRequest
)
from .service import email_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/email", tags=["email"])


@router.post("/send", response_model=EmailResponse)
async def send_email(request: EmailRequest):
    """
    Envia um e-mail personalizado
    
    Args:
        request: Dados do e-mail a ser enviado
        
    Returns:
        EmailResponse: Status do envio
    """
    try:
        success = await email_service.send_email(
            to=request.to,
            subject=request.subject,
            html_content=request.html_content,
            text_content=request.text_content,
            cc=request.cc,
            bcc=request.bcc
        )
        
        if success:
            return EmailResponse(
                success=True,
                message="E-mail enviado com sucesso",
                recipients=request.to
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Falha ao enviar e-mail"
            )
            
    except Exception as e:
        logger.error(f"Erro ao enviar e-mail: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )


@router.post("/send-with-attachments", response_model=EmailResponse)
async def send_email_with_attachments(request: EmailWithAttachmentsRequest):
    """
    Envia um e-mail com anexos
    
    Args:
        request: Dados do e-mail com anexos
        
    Returns:
        EmailResponse: Status do envio
    """
    try:
        # Converter anexos para o formato esperado pelo serviço
        attachments = None
        if request.attachments:
            attachments = [
                {
                    "filename": att.filename,
                    "content": att.content,
                    "content_type": att.content_type
                }
                for att in request.attachments
            ]
        
        success = await email_service.send_email(
            to=request.to,
            subject=request.subject,
            html_content=request.html_content,
            text_content=request.text_content,
            cc=request.cc,
            bcc=request.bcc,
            attachments=attachments
        )
        
        if success:
            return EmailResponse(
                success=True,
                message="E-mail com anexos enviado com sucesso",
                recipients=request.to
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Falha ao enviar e-mail com anexos"
            )
            
    except Exception as e:
        logger.error(f"Erro ao enviar e-mail com anexos: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )


@router.post("/reset-password", response_model=EmailResponse)
async def send_password_reset_email(request: ResetPasswordEmailRequest):
    """
    Envia e-mail de redefinição de senha
    
    Args:
        request: Dados para redefinição de senha
        
    Returns:
        EmailResponse: Status do envio
    """
    try:
        success = await email_service.send_password_reset_email(
            user_email=request.user_email,
            user_name=request.user_name,
            reset_token=request.reset_token,
            reset_url=request.reset_url
        )
        
        if success:
            return EmailResponse(
                success=True,
                message="E-mail de redefinição de senha enviado com sucesso",
                recipients=[request.user_email]
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Falha ao enviar e-mail de redefinição de senha"
            )
            
    except Exception as e:
        logger.error(f"Erro ao enviar e-mail de redefinição: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )


@router.get("/health")
async def email_health_check():
    """
    Verifica a saúde do serviço de e-mail
    
    Returns:
        dict: Status do serviço
    """
    try:
        # Verificar se as configurações estão corretas
        config = email_service.config
        
        return {
            "status": "healthy",
            "service": "email",
            "smtp_host": config.smtp_host,
            "smtp_port": config.smtp_port,
            "mail_from": config.mail_from
        }
        
    except Exception as e:
        logger.error(f"Erro no health check do e-mail: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Serviço de e-mail indisponível: {str(e)}"
        )
