from typing import Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import Request, HTTPException
import logging

logger = logging.getLogger(__name__)

class StatsService:
    def __init__(self, request: Request):
        self.db: AsyncIOMotorDatabase = request.app.mongodb
        self.users_collection = self.db.users
        self.user_status_collection = self.db.user_status
        self.plans_collection = self.db.plans

    async def get_stats(self) -> Dict[str, Any]:
        """Calcula estatísticas do dashboard"""
        try:
            # Busca todos os usuários
            users = []
            async for user in self.users_collection.find():
                user_id = str(user["_id"])
                user_status = await self.user_status_collection.find_one({"user_id": user_id})
                
                email_verified = user.get("email_verified", False)
                status_val = user_status.get("status", "new") if user_status else "new"
                
                if status_val in ["active", "completed"] and email_verified:
                    status = "active"
                elif status_val == "suspended":
                    status = "suspended"
                else:
                    status = "inactive"
                
                plan = user_status.get("selected_plan", "free") if user_status else "free"
                
                users.append({
                    "status": status,
                    "plan": plan,
                })
            
            # Calcula estatísticas
            total_users = len(users)
            active_users = len([u for u in users if u["status"] == "active"])
            inactive_users = len([u for u in users if u["status"] == "inactive"])
            suspended_users = len([u for u in users if u["status"] == "suspended"])
            
            # Distribuição de planos
            plan_distribution = {
                "free": len([u for u in users if u["plan"] == "free"]),
                "basic": len([u for u in users if u["plan"] == "basic"]),
                "pro": len([u for u in users if u["plan"] == "pro"]),
                "enterprise": len([u for u in users if u["plan"] == "enterprise"]),
            }
            
            # Calcula receita total (busca preços dos planos)
            plans = {}
            async for plan in self.plans_collection.find():
                plans[plan.get("type", "free")] = plan.get("price", 0.0)
            
            # Se não houver planos no DB, usa valores padrão
            if not plans:
                plans = {"free": 0.0, "basic": 29.0, "pro": 99.0, "enterprise": 299.0}
            
            total_revenue = sum(
                plans.get(user["plan"], 0.0) for user in users
            )
            
            return {
                "totalUsers": total_users,
                "activeUsers": active_users,
                "inactiveUsers": inactive_users,
                "suspendedUsers": suspended_users,
                "totalRevenue": total_revenue,
                "planDistribution": plan_distribution,
            }
        except Exception as e:
            logger.error(f"Erro ao calcular estatísticas: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao calcular estatísticas: {str(e)}")
