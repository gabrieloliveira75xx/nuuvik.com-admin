from fastapi import APIRouter, HTTPException, Request, Depends
from typing import List
from .schemas import PlanResponse, PlanCreate, PlanUpdate
from .service import PlansService
from ...auth.login import get_current_user

router = APIRouter(prefix="/api/admin/plans", tags=["Admin - Plans"])

@router.get("", response_model=List[PlanResponse])
async def list_plans(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Lista todos os planos"""
    try:
        service = PlansService(request)
        plans = await service.list_plans()
        return plans
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{plan_id}", response_model=PlanResponse)
async def get_plan(
    plan_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Obtém um plano por ID"""
    try:
        service = PlansService(request)
        return await service.get_plan(plan_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("", response_model=PlanResponse)
async def create_plan(
    plan_data: PlanCreate,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Cria um novo plano"""
    try:
        service = PlansService(request)
        return await service.create_plan(plan_data.dict())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{plan_id}", response_model=PlanResponse)
async def update_plan(
    plan_id: str,
    updates: PlanUpdate,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Atualiza um plano"""
    try:
        service = PlansService(request)
        return await service.update_plan(plan_id, updates.dict(exclude_unset=True))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
