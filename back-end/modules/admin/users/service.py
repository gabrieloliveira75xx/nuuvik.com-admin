from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import Request, HTTPException
from bson import ObjectId
from datetime import datetime
import bcrypt
import logging

logger = logging.getLogger(__name__)

class UsersService:
    def __init__(self, request: Request):
        self.db: AsyncIOMotorDatabase = request.app.mongodb
        self.users_collection = self.db.users
        self.user_status_collection = self.db.user_status

    async def list_users(self) -> List[Dict[str, Any]]:
        """Lista todos os usuários"""
        try:
            users = []
            async for user in self.users_collection.find():
                user_id = str(user["_id"])
                
                # Busca status do usuário
                user_status = await self.user_status_collection.find_one({"user_id": user_id})
                
                # Extrai domínio do email ou usa subdomínio do status
                email = user.get("email", "")
                domain = user_status.get("website_subdomain", "") if user_status else ""
                if not domain and email:
                    domain = email.split("@")[1] if "@" in email else email
                
                # Extrai plano do status
                plan = user_status.get("selected_plan", "free") if user_status else "free"
                
                # Extrai status (active/inactive baseado em email_verified e status do user_status)
                email_verified = user.get("email_verified", False)
                status_val = user_status.get("status", "new") if user_status else "new"
                
                if status_val in ["active", "completed"] and email_verified:
                    status = "active"
                elif status_val == "new" and not email_verified:
                    status = "inactive"
                else:
                    status = "inactive"
                
                # Último login (pode ser adicionado ao modelo de usuário depois)
                last_login = user.get("last_login")
                
                users.append({
                    "id": user_id,
                    "name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip() or email,
                    "email": email,
                    "domain": domain or email.split("@")[0] if "@" in email else email,
                    "plan": plan,
                    "status": status,
                    "createdAt": user.get("created_at", datetime.utcnow()),
                    "lastLogin": last_login or user.get("created_at", datetime.utcnow()),
                })
            
            return users
        except Exception as e:
            logger.error(f"Erro ao listar usuários: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao listar usuários: {str(e)}")

    async def get_user(self, user_id: str) -> Dict[str, Any]:
        """Obtém um usuário por ID"""
        try:
            user = await self.users_collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise HTTPException(status_code=404, detail="Usuário não encontrado")
            
            user_status = await self.user_status_collection.find_one({"user_id": user_id})
            
            email = user.get("email", "")
            domain = user_status.get("website_subdomain", "") if user_status else ""
            if not domain and email:
                domain = email.split("@")[1] if "@" in email else email
            
            plan = user_status.get("selected_plan", "free") if user_status else "free"
            
            email_verified = user.get("email_verified", False)
            status_val = user_status.get("status", "new") if user_status else "new"
            
            if status_val in ["active", "completed"] and email_verified:
                status = "active"
            else:
                status = "inactive"
            
            return {
                "id": str(user["_id"]),
                "name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip() or email,
                "email": email,
                "domain": domain or email.split("@")[0] if "@" in email else email,
                "plan": plan,
                "status": status,
                "createdAt": user.get("created_at", datetime.utcnow()),
                "lastLogin": user.get("last_login") or user.get("created_at", datetime.utcnow()),
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro ao obter usuário: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao obter usuário: {str(e)}")

    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria um novo usuário"""
        try:
            # Hash da senha
            hashed_password = bcrypt.hashpw(
                user_data["password"].encode('utf-8'),
                bcrypt.gensalt()
            )
            
            # Separa nome completo
            name_parts = user_data["name"].split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""
            
            user_doc = {
                "firstName": first_name,
                "lastName": last_name,
                "email": user_data["email"],
                "password": hashed_password,
                "email_verified": user_data.get("status") == "active",
                "created_at": datetime.utcnow(),
            }
            
            result = await self.users_collection.insert_one(user_doc)
            user_id = str(result.inserted_id)
            
            # Cria status do usuário
            await self.user_status_collection.insert_one({
                "user_id": user_id,
                "status": "new" if user_data.get("status") != "active" else "active",
                "selected_plan": user_data.get("plan", "free"),
                "access_level": "level_0",
                "introduction_completed": False,
                "setup_completed": False,
                "profile_completed": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            })
            
            return await self.get_user(user_id)
        except Exception as e:
            logger.error(f"Erro ao criar usuário: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao criar usuário: {str(e)}")

    async def update_user(self, user_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Atualiza um usuário"""
        try:
            update_data = {}
            
            if "name" in updates:
                name_parts = updates["name"].split(" ", 1)
                update_data["firstName"] = name_parts[0]
                update_data["lastName"] = name_parts[1] if len(name_parts) > 1 else ""
            
            if "email" in updates:
                update_data["email"] = updates["email"]
            
            if update_data:
                update_data["updated_at"] = datetime.utcnow()
                await self.users_collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {"$set": update_data}
                )
            
            # Atualiza user_status se necessário
            status_updates = {}
            if "plan" in updates:
                status_updates["selected_plan"] = updates["plan"]
            if "status" in updates:
                status_updates["status"] = "active" if updates["status"] == "active" else "new"
                # Também atualiza email_verified no user
                await self.users_collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {"$set": {"email_verified": updates["status"] == "active"}}
                )
            
            if status_updates:
                status_updates["updated_at"] = datetime.utcnow()
                await self.user_status_collection.update_one(
                    {"user_id": user_id},
                    {"$set": status_updates},
                    upsert=True
                )
            
            return await self.get_user(user_id)
        except Exception as e:
            logger.error(f"Erro ao atualizar usuário: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao atualizar usuário: {str(e)}")

    async def delete_user(self, user_id: str) -> None:
        """Deleta um usuário"""
        try:
            await self.users_collection.delete_one({"_id": ObjectId(user_id)})
            await self.user_status_collection.delete_one({"user_id": user_id})
        except Exception as e:
            logger.error(f"Erro ao deletar usuário: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao deletar usuário: {str(e)}")

    async def delete_bulk_users(self, user_ids: List[str]) -> None:
        """Deleta múltiplos usuários"""
        try:
            object_ids = [ObjectId(uid) for uid in user_ids]
            await self.users_collection.delete_many({"_id": {"$in": object_ids}})
            await self.user_status_collection.delete_many({"user_id": {"$in": user_ids}})
        except Exception as e:
            logger.error(f"Erro ao deletar usuários em massa: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao deletar usuários: {str(e)}")

    async def change_password(self, user_id: str, new_password: str) -> None:
        """Altera a senha de um usuário"""
        try:
            hashed_password = bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            )
            await self.users_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"password": hashed_password, "updated_at": datetime.utcnow()}}
            )
        except Exception as e:
            logger.error(f"Erro ao alterar senha: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao alterar senha: {str(e)}")
