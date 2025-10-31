from fastapi import APIRouter, HTTPException, Request, Depends
from typing import List
from .schemas import UserResponse, UserUpdate, UserCreate, UserPasswordUpdate
from .service import UsersService
from ...auth.login import get_current_user

router = APIRouter(prefix="/api/admin/users", tags=["Admin - Users"])

@router.get("", response_model=List[UserResponse])
async def list_users(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Lista todos os usuários"""
    try:
        service = UsersService(request)
        users = await service.list_users()
        return users
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Obtém um usuário por ID"""
    try:
        service = UsersService(request)
        return await service.get_user(user_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Cria um novo usuário"""
    try:
        service = UsersService(request)
        return await service.create_user(user_data.dict())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    updates: UserUpdate,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Atualiza um usuário"""
    try:
        service = UsersService(request)
        return await service.update_user(user_id, updates.dict(exclude_unset=True))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Deleta um usuário"""
    try:
        service = UsersService(request)
        await service.delete_user(user_id)
        return {"message": "Usuário deletado com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bulk-delete")
async def delete_bulk_users(
    user_ids: List[str],
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Deleta múltiplos usuários"""
    try:
        service = UsersService(request)
        await service.delete_bulk_users(user_ids)
        return {"message": f"{len(user_ids)} usuário(s) deletado(s) com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{user_id}/password")
async def change_password(
    user_id: str,
    password_data: UserPasswordUpdate,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Altera a senha de um usuário"""
    try:
        service = UsersService(request)
        await service.change_password(user_id, password_data.password)
        return {"message": "Senha alterada com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
