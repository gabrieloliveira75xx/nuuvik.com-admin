from fastapi import APIRouter, Depends, HTTPException, status, Request
from typing import Dict, Any
from ..auth.login import get_current_user
from .schemas import UserProfileUpdate
from .service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/profile", response_model=Dict[str, Any])
async def get_user_profile(
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Retorna os dados completos do perfil do usuário.
    """
    try:
        service = DashboardService(request)
        profile = await service.get_user_profile(current_user["id"])
        return profile
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.patch("/profile", response_model=Dict[str, Any])
async def update_user_profile(
    request: Request,
    profile_data: UserProfileUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Atualiza os dados do perfil do usuário.
    """
    try:
        service = DashboardService(request)
        updated_profile = await service.update_user_profile(current_user["id"], profile_data)
        return updated_profile
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        ) 