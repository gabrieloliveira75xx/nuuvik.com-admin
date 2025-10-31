from fastapi import APIRouter, HTTPException, Request, Depends
from .schemas import DashboardStatsResponse
from .service import StatsService
from ...auth.login import get_current_user

router = APIRouter(prefix="/api/admin/stats", tags=["Admin - Stats"])

@router.get("", response_model=DashboardStatsResponse)
async def get_stats(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Obtém estatísticas do dashboard"""
    try:
        service = StatsService(request)
        return await service.get_stats()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
