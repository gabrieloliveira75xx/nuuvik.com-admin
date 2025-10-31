from typing import List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import Request, HTTPException
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PlansService:
    def __init__(self, request: Request):
        self.db: AsyncIOMotorDatabase = request.app.mongodb
        self.plans_collection = self.db.plans

    async def list_plans(self) -> List[Dict[str, Any]]:
        """Lista todos os planos"""
        try:
            plans = []
            async for plan in self.plans_collection.find():
                plans.append({
                    "id": str(plan["_id"]),
                    "name": plan.get("name", ""),
                    "type": plan.get("type", "free"),
                    "price": plan.get("price", 0.0),
                    "features": plan.get("features", []),
                    "maxUsers": plan.get("maxUsers", 1),
                    "maxStorage": plan.get("maxStorage", 1),
                    "active": plan.get("active", True),
                })
            
            # Se não houver planos, retorna os padrão
            if not plans:
                return self._get_default_plans()
            
            return plans
        except Exception as e:
            logger.error(f"Erro ao listar planos: {str(e)}")
            # Retorna planos padrão em caso de erro
            return self._get_default_plans()

    def _get_default_plans(self) -> List[Dict[str, Any]]:
        """Retorna os planos padrão"""
        return [
            {
                "id": "1",
                "name": "Gratuito",
                "type": "free",
                "price": 0.0,
                "features": ["1 usuário", "1GB armazenamento", "Suporte por email"],
                "maxUsers": 1,
                "maxStorage": 1,
                "active": True,
            },
            {
                "id": "2",
                "name": "Básico",
                "type": "basic",
                "price": 29.0,
                "features": ["5 usuários", "10GB armazenamento", "Suporte prioritário", "API básica"],
                "maxUsers": 5,
                "maxStorage": 10,
                "active": True,
            },
            {
                "id": "3",
                "name": "Profissional",
                "type": "pro",
                "price": 99.0,
                "features": ["20 usuários", "100GB armazenamento", "Suporte 24/7", "API completa", "Integrações"],
                "maxUsers": 20,
                "maxStorage": 100,
                "active": True,
            },
            {
                "id": "4",
                "name": "Enterprise",
                "type": "enterprise",
                "price": 299.0,
                "features": [
                    "Usuários ilimitados",
                    "1TB armazenamento",
                    "Suporte dedicado",
                    "API completa",
                    "Integrações",
                    "SLA garantido",
                ],
                "maxUsers": -1,
                "maxStorage": 1000,
                "active": True,
            },
        ]

    async def get_plan(self, plan_id: str) -> Dict[str, Any]:
        """Obtém um plano por ID"""
        try:
            plan = await self.plans_collection.find_one({"_id": ObjectId(plan_id)})
            if not plan:
                raise HTTPException(status_code=404, detail="Plano não encontrado")
            
            return {
                "id": str(plan["_id"]),
                "name": plan.get("name", ""),
                "type": plan.get("type", "free"),
                "price": plan.get("price", 0.0),
                "features": plan.get("features", []),
                "maxUsers": plan.get("maxUsers", 1),
                "maxStorage": plan.get("maxStorage", 1),
                "active": plan.get("active", True),
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro ao obter plano: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao obter plano: {str(e)}")

    async def create_plan(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria um novo plano"""
        try:
            plan_doc = {
                **plan_data,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            result = await self.plans_collection.insert_one(plan_doc)
            return await self.get_plan(str(result.inserted_id))
        except Exception as e:
            logger.error(f"Erro ao criar plano: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao criar plano: {str(e)}")

    async def update_plan(self, plan_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Atualiza um plano"""
        try:
            updates["updated_at"] = datetime.utcnow()
            await self.plans_collection.update_one(
                {"_id": ObjectId(plan_id)},
                {"$set": updates}
            )
            return await self.get_plan(plan_id)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro ao atualizar plano: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao atualizar plano: {str(e)}")
