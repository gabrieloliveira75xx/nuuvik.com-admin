from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .service import UserStatusService
from .schemas import (UpdateUserStatusRequest, UserStatusResponse, CheckAccessRequest, CheckAccessResponse,
                      SelectTemplateRequest, SelectTemplateResponse, SelectPlanRequest, SelectPlanResponse)
import logging
import os
from jose import JWTError, jwt
from datetime import datetime

router = APIRouter(prefix="/user-status", tags=["User Status"])
security = HTTPBearer()

# Usar a mesma SECRET_KEY que o módulo de auth
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "eyJ0ZXN0X2tleSI6ICJqZGt2anNka3YxMjM0ISQjIn0=")
ALGORITHM = "HS256"

async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), request: Request = None) -> str:
    """Extrai o ID do usuário do token JWT"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return user_id
    except JWTError as e:
        logging.error(f"Erro ao decodificar token: {str(e)}")
        raise HTTPException(status_code=401, detail="Token inválido")

# Endpoint para obter o status do usuário
@router.get("/status", response_model=UserStatusResponse)
async def get_user_status(request: Request, user_id: str = Depends(get_current_user_id)):
    """Obtém o status atual do usuário"""
    try:
        logging.info(f"Buscando status para usuário {user_id}")
        service = UserStatusService(request)
        user_status = await service.get_user_status(user_id)
        return UserStatusResponse(
            success=True,
            message="Status obtido com sucesso",
            data=user_status
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar status do usuário: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erro ao obter status do usuário")

# Novo endpoint para verificar disponibilidade de subdomínio
@router.get("/check-subdomain/{subdomain}")
async def check_subdomain_availability(request: Request, subdomain: str, user_id: str = Depends(get_current_user_id)):
    """Verifica se um subdomínio está disponível"""
    try:
        logging.info(f"Verificando disponibilidade do subdomínio: {subdomain}")
        service = UserStatusService(request)
        
        # Buscar se existe outro usuário com este subdomínio
        existing = await service.db.user_status.find_one({
            "website_subdomain": subdomain,
            "user_id": {"$ne": user_id}  # Excluir o usuário atual
        })
        
        if existing:
            return {
                "success": False,
                "available": False,
                "message": f"Subdomínio '{subdomain}' já está em uso"
            }
        
        return {
            "success": True,
            "available": True,
            "message": "Subdomínio disponível"
        }
    except Exception as e:
        logging.error(f"Erro ao verificar subdomínio: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao verificar disponibilidade")

# Endpoint para obter o progresso do usuário
@router.get("/progress")
async def get_user_progress(request: Request, user_id: str = Depends(get_current_user_id)):
    """Obtém o progresso do usuário no onboarding"""
    try:
        service = UserStatusService(request)
        progress = await service.get_user_progress(user_id)
        return {
            "success": True,
            "message": "Progresso obtido com sucesso",
            "data": progress
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar progresso: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao obter progresso")

# Endpoint para atualizar o status do usuário
@router.patch("/update", response_model=UserStatusResponse)
async def update_user_status(request: Request, update_data: UpdateUserStatusRequest, user_id: str = Depends(get_current_user_id)):
    """Atualiza o status do usuário"""
    try:
        logging.info(f"Request recebido para usuário {user_id}")
        logging.info(f"Dados recebidos: {update_data.dict()}")
        service = UserStatusService(request)
        updated_status = await service.update_user_status(user_id, update_data)
        return UserStatusResponse(
            success=True,
            message="Status atualizado com sucesso",
            data=updated_status
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao atualizar status: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erro ao atualizar status")

# Endpoint para verificar acesso a uma rota
@router.post("/check-access", response_model=CheckAccessResponse)
async def check_route_access(request: Request, check_data: CheckAccessRequest, user_id: str = Depends(get_current_user_id)):
    """Verifica se o usuário tem acesso a uma rota específica"""
    try:
        service = UserStatusService(request)
        return await service.check_route_access(user_id, check_data.route)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao verificar acesso: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao verificar acesso")

# Endpoint para selecionar template
@router.post("/select-template", response_model=SelectTemplateResponse)
async def select_template(request: Request, template_data: SelectTemplateRequest, user_id: str = Depends(get_current_user_id)):
    """Seleciona um template para o usuário"""
    try:
        service = UserStatusService(request)
        updated_status = await service.select_template(user_id, template_data.template_id)
        return SelectTemplateResponse(
            success=True,
            message="Template selecionado com sucesso",
            data=updated_status
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao selecionar template: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao selecionar template")

# Endpoint para selecionar plano
@router.post("/select-plan", response_model=SelectPlanResponse)
async def select_plan(request: Request, plan_data: SelectPlanRequest, user_id: str = Depends(get_current_user_id)):
    """Seleciona um plano para o usuário"""
    try:
        service = UserStatusService(request)
        updated_status = await service.select_plan(user_id, plan_data)
        return SelectPlanResponse(
            success=True,
            message="Plano selecionado com sucesso",
            data=updated_status
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao selecionar plano: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao selecionar plano")

# Endpoint para resetar o status do usuário (útil para testes)
@router.post("/reset", response_model=UserStatusResponse)
async def reset_user_status(request: Request, user_id: str = Depends(get_current_user_id)):
    """Reseta o status do usuário para o estado inicial"""
    try:
        service = UserStatusService(request)
        reset_status = await service.reset_user_status(user_id)
        return UserStatusResponse(
            success=True,
            message="Status resetado com sucesso",
            data=reset_status
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao resetar status: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro ao resetar status")
