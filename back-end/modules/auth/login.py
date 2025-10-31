from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr
from motor.motor_asyncio import AsyncIOMotorDatabase
import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from bson import ObjectId
import os

router = APIRouter()

# Configuração do JWT
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "eyJ0ZXN0X2tleSI6ICJqZGt2anNka3YxMjM0ISQjIn0=")  # Em produção, use uma variável de ambiente
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Modelos
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_status: Optional[Dict[str, Any]] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# Função para obter o banco de dados
async def get_database(request: Request) -> AsyncIOMotorDatabase:
    return request.app.mongodb

# Função para obter o usuário atual
async def get_current_user(request: Request) -> Dict[str, Any]:
    auth_header = request.headers.get("Authorization")
    token = None

    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
    else:
        # Se não houver cabeçalho Authorization, tenta obter do cookie 'access_token'
        token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Não autenticado: Token não encontrado no cabeçalho Authorization ou cookies"
        )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Token inválido: user_id ausente"
            )

        db = await get_database(request)
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Usuário não encontrado"
            )

        return {
            "id": str(user["_id"]),
            "email": user["email"],
            "first_name": user.get("first_name", ""),
            "last_name": user.get("last_name", ""),
            "phone": user.get("phone", "")
        }

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token expirado"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor ao processar token: {str(e)}"
        )

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_user_status(request: Request, user_id: str) -> Dict[str, Any]:
    """
    Obtém o status do usuário para incluir na resposta de login.
    """
    try:
        db = await get_database(request)
        status_collection = db.user_status
        
        # Busca o status do usuário
        status_doc = await status_collection.find_one({"user_id": user_id})
        
        if not status_doc:
            # Cria um status padrão para usuário novo
            default_status = {
                "user_id": user_id,
                "status": "new",
                "access_level": "level_0",
                "introduction_completed": False,
                "setup_completed": False,
                "profile_completed": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = await status_collection.insert_one(default_status)
            default_status["_id"] = str(result.inserted_id)
            
            return default_status
        
        # Converte ObjectId para string
        status_doc["_id"] = str(status_doc["_id"])
        return status_doc
        
    except Exception as e:
        # Se houver erro ao obter status, retorna um status padrão
        return {
            "user_id": user_id,
            "status": "new",
            "access_level": "level_0",
            "introduction_completed": False,
            "setup_completed": False,
            "profile_completed": False
        }

@router.post("/login")
async def login(request: Request, login_data: LoginRequest):
    """
    Endpoint de login que retorna tokens e status do usuário.
    """
    try:
        db = await get_database(request)
        
        # Busca o usuário pelo email
        user = await db.users.find_one({"email": login_data.email})
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Credenciais inválidas"
            )

        # Verifica a senha
        stored_password = user["password"]
        if isinstance(stored_password, str):
            stored_password = stored_password.encode('utf-8')
        
        if not bcrypt.checkpw(login_data.password.encode('utf-8'), stored_password):
            raise HTTPException(
                status_code=401,
                detail="Credenciais inválidas"
            )

        # Verifica se o e-mail foi confirmado
        if not user.get("email_verified", False):
            raise HTTPException(
                status_code=403,
                detail="E-mail não confirmado. Por favor, verifique seu e-mail e confirme sua conta antes de fazer login."
            )

        # Cria os tokens
        user_id = str(user["_id"])
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        access_token = create_access_token(
            data={"sub": user_id}, 
            expires_delta=access_token_expires
        )
        refresh_token = create_refresh_token(data={"sub": user_id})

        # Obtém o status do usuário
        user_status = await get_user_status(request, user_id)

        # Atualiza o refresh token no banco
        await db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {"refresh_token": refresh_token}}
        )

        # Prepara a resposta
        response_data = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user_status": user_status,
            "user": {
                "id": user_id,
                "email": user["email"],
                "first_name": user.get("first_name", ""),
                "last_name": user.get("last_name", ""),
                "phone": user.get("phone", "")
            }
        }

        return response_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        )

@router.post("/refresh-token")
async def refresh_token(request: Request, refresh_data: RefreshTokenRequest):
    """
    Endpoint para renovar o access token usando o refresh token.
    """
    try:
        db = await get_database(request)
        
        # Decodifica o refresh token
        try:
            payload = jwt.decode(refresh_data.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=401,
                    detail="Refresh token inválido"
                )
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Refresh token expirado"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=401,
                detail="Refresh token inválido"
            )

        # Verifica se o refresh token está no banco
        user = await db.users.find_one({
            "_id": ObjectId(user_id),
            "refresh_token": refresh_data.refresh_token
        })
        
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Refresh token inválido"
            )

        # Cria um novo access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(
            data={"sub": user_id}, 
            expires_delta=access_token_expires
        )

        # Obtém o status atualizado do usuário
        user_status = await get_user_status(request, user_id)

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "user_status": user_status
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        )

@router.post("/logout")
async def logout(request: Request):
    """
    Endpoint para logout que invalida o refresh token.
    """
    try:
        # Obtém o usuário atual
        current_user = await get_current_user(request)
        user_id = current_user["id"]
        
        db = await get_database(request)
        
        # Remove o refresh token do banco
        await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$unset": {"refresh_token": ""}}
        )

        return {"message": "Logout realizado com sucesso"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        )

@router.get("/me")
async def get_current_user_info(request: Request):
    """
    Endpoint para obter informações do usuário atual.
    """
    try:
        current_user = await get_current_user(request)
        user_id = current_user["id"]
        
        # Obtém o status atualizado do usuário
        user_status = await get_user_status(request, user_id)
        
        return {
            "user": current_user,
            "status": user_status
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        ) 