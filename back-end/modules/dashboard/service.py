from typing import Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Request
from .schemas import UserProfileUpdate
from datetime import datetime
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class DashboardService:
    def __init__(self, request: Request):
        self.db = request.app.mongodb
        self.collection = self.db.users

    async def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """
        Obtém os dados completos do perfil do usuário.
        """
        try:
            user = await self.collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise Exception("Usuário não encontrado")

            # Remove campos sensíveis
            user.pop("password", None)
            user.pop("refresh_token", None)
            
            return {
                "id": str(user["_id"]),
                "first_name": user.get("firstName", ""),
                "last_name": user.get("lastName", ""),
                "email": user.get("email", ""),
                "phone": user.get("phone", ""),
                "avatar": user.get("avatar", ""),
                "created_at": user.get("created_at", datetime.utcnow()),
                "updated_at": user.get("updated_at", datetime.utcnow())
            }
        except Exception as e:
            logger.error(f"Erro ao obter perfil: {str(e)}")
            raise Exception(f"Erro ao obter perfil: {str(e)}")

    async def update_user_profile(self, user_id: str, profile_data: UserProfileUpdate) -> Dict[str, Any]:
        """
        Atualiza os dados do perfil do usuário.
        """
        try:
            # Prepara os dados para atualização
            update_data = profile_data.dict(exclude_unset=True)
            logger.info(f"Dados recebidos para atualização: {update_data}")
            
            if not update_data:
                raise Exception("Nenhum dado para atualizar")

            # Converte os nomes dos campos para o formato do banco
            if "first_name" in update_data:
                update_data["firstName"] = update_data.pop("first_name")
            if "last_name" in update_data:
                update_data["lastName"] = update_data.pop("last_name")

            # Remove campos vazios
            update_data = {k: v for k, v in update_data.items() if v is not None and v != ""}

            # Adiciona timestamp de atualização
            update_data["updated_at"] = datetime.utcnow()

            logger.info(f"Dados a serem atualizados: {update_data}")

            # Atualiza o documento
            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )

            if result.modified_count == 0:
                logger.warning("Nenhum documento foi modificado")
                # Não lança exceção, apenas retorna o perfil atual
                return await self.get_user_profile(user_id)

            # Retorna o perfil atualizado
            return await self.get_user_profile(user_id)
        except Exception as e:
            logger.error(f"Erro ao atualizar perfil: {str(e)}")
            raise Exception(f"Erro ao atualizar perfil: {str(e)}") 