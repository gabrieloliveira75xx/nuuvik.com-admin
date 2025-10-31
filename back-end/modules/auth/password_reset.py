"""
Módulo de redefinição de senha
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional
from datetime import datetime
from fastapi import Request
import os
import logging

# Importar módulo de e-mail
from ..e_mail import email_service

router = APIRouter()

# Modelos
class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetResponse(BaseModel):
    message: str
    success: bool

# Função para obter o banco de dados
async def get_database(request: Request) -> AsyncIOMotorDatabase:
    return request.app.mongodb

# Função para verificar se o email existe
async def get_user_by_email(db: AsyncIOMotorDatabase, email: str) -> Optional[dict]:
    user = await db.users.find_one({"email": email})
    return user

@router.post("/request-reset", response_model=PasswordResetResponse)
async def request_password_reset(
    request_data: PasswordResetRequest,
    request: Request
):
    """
    Solicita recuperação de senha - envia a senha atual por e-mail
    """
    try:
        db = await get_database(request)
        
        # Verificar se o usuário existe
        user = await get_user_by_email(db, request_data.email)
        if not user:
            # Por segurança, retornar sucesso mesmo se o e-mail não existir
            return PasswordResetResponse(
                message="Se o e-mail estiver cadastrado, você receberá sua senha atual.",
                success=True
            )
        
        # Verificar se o usuário tem a senha em texto claro armazenada
        raw_password = user.get("raw_password")
        if not raw_password:
            # Se não tiver senha em texto claro, não é possível recuperar
            raise HTTPException(
                status_code=400,
                detail="Não é possível recuperar a senha para esta conta. Entre em contato com o suporte."
            )
        
        # Enviar e-mail com a senha atual
        try:
            user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
            if not user_name:
                user_name = user.get('email', 'Usuário')
            
            email_sent = await email_service.send_password_recovery_email(
                user_email=user["email"],
                user_name=user_name,
                password=raw_password
            )
            
            if email_sent:
                logging.info(f"E-mail de recuperação de senha enviado para {user['email']}")
            else:
                logging.warning(f"Falha ao enviar e-mail de recuperação para {user['email']}")
                raise HTTPException(
                    status_code=500,
                    detail="Erro ao enviar e-mail de recuperação"
                )
                
        except HTTPException:
            raise
        except Exception as e:
            logging.error(f"Erro ao enviar e-mail de recuperação: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Erro ao enviar e-mail de recuperação"
            )
        
        return PasswordResetResponse(
            message="Se o e-mail estiver cadastrado, você receberá sua senha atual.",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao solicitar recuperação de senha: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Erro interno do servidor"
        )
