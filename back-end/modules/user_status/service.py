from typing import Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Request, HTTPException
from .schemas import (UserStatusSchema, UserStatus, UserAccessLevel, UpdateUserStatusRequest, CheckAccessRequest, CheckAccessResponse, SelectPlanRequest)
from datetime import datetime
from bson import ObjectId
import logging

class UserStatusService:
    def __init__(self, request: Request):
        self.request = request
        self.db = request.app.mongodb
        self.logger = logging.getLogger(__name__)
        # Criar índices quando o serviço for inicializado
        import asyncio
        try:
            asyncio.create_task(self._create_indexes())
        except Exception as e:
            self.logger.error(f"Erro ao agendar criação de índices: {str(e)}")

    async def get_user_status(self, user_id: str) -> UserStatusSchema:
        """Busca o status do usuário, criando um padrão se não existir"""
        try:
            # Buscar status existente
            status_doc = await self.db.user_status.find_one({"user_id": user_id})
            
            if not status_doc:
                # Criar status padrão se não existir
                status_doc = await self._create_default_status(user_id)
            
            # Converter timestamps de datetime para string se necessário
            if status_doc:
                for field in ['created_at', 'updated_at', 'introduction_completed_at', 'setup_completed_at', 
                             'profile_completed_at', 'template_selected_at', 'plan_selected_at']:
                    if field in status_doc and status_doc[field] is not None:
                        if hasattr(status_doc[field], 'isoformat'):
                            status_doc[field] = status_doc[field].isoformat()
            
            return UserStatusSchema(**status_doc)
            
        except Exception as e:
            self.logger.error(f"Erro ao buscar status do usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao buscar status do usuário")

    async def _create_indexes(self):
        """Cria índices necessários para o collection user_status"""
        try:
            # Índice único para website_subdomain
            await self.db.user_status.create_index(
                "website_subdomain", 
                unique=True, 
                sparse=True  # sparse=True permite valores null/undefined
            )
            
            # Índice para user_id
            await self.db.user_status.create_index("user_id", unique=True)
            
            self.logger.info("Índices do user_status criados com sucesso")
        except Exception as e:
            self.logger.error(f"Erro ao criar índices: {str(e)}")

    async def _create_default_status(self, user_id: str) -> Dict[str, Any]:
        """Cria um status padrão para o usuário"""
        try:
            default_status = {
                "user_id": user_id,
                "status": "new",
                "access_level": "level_0",
                "introduction_completed": False,
                "setup_completed": False,
                "profile_completed": False,
                "selected_template": None,
                "template_selected_at": None,
                "selected_plan": None,
                "plan_selected_at": None,
                "introduction_completed_at": None,
                "setup_completed_at": None,
                "profile_completed_at": None,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            
            result = await self.db.user_status.insert_one(default_status)
            default_status["_id"] = str(result.inserted_id)
            
            return default_status
            
        except Exception as e:
            self.logger.error(f"Erro ao criar status padrão para usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao criar status padrão")

    async def update_user_status(self, user_id: str, update_data: UpdateUserStatusRequest) -> UserStatusSchema:
        """Atualiza o status do usuário e recalcula o nível de acesso"""
        try:
            self.logger.info(f"Iniciando atualização para usuário {user_id}")
            self.logger.info(f"Dados recebidos: {update_data.dict()}")
            # Preparar dados para atualização
            update_fields = {}
            if update_data.status is not None:
                update_fields["status"] = update_data.status
            if update_data.access_level is not None:
                update_fields["access_level"] = update_data.access_level
            if update_data.introduction_completed is not None:
                update_fields["introduction_completed"] = update_data.introduction_completed
                if update_data.introduction_completed:
                    update_fields["introduction_completed_at"] = datetime.utcnow().isoformat()
            if update_data.setup_completed is not None:
                update_fields["setup_completed"] = update_data.setup_completed
                if update_data.setup_completed:
                    update_fields["setup_completed_at"] = datetime.utcnow().isoformat()
                    # Se completou o setup, automaticamente marcar introdução como completa também
                    update_fields["introduction_completed"] = True
                    if not update_fields.get("introduction_completed_at"):
                        update_fields["introduction_completed_at"] = datetime.utcnow().isoformat()
            if update_data.profile_completed is not None:
                update_fields["profile_completed"] = update_data.profile_completed
                if update_data.profile_completed:
                    update_fields["profile_completed_at"] = datetime.utcnow().isoformat()
            if update_data.selected_template is not None:
                update_fields["selected_template"] = update_data.selected_template
                update_fields["template_selected_at"] = datetime.utcnow().isoformat()
            # Campo selected_plan foi removido do schema
            # Usar plan_id em seu lugar
            
            # Novos campos para planos
            if update_data.plan_id is not None:
                update_fields["plan_id"] = update_data.plan_id
                update_fields["selected_plan"] = update_data.plan_id  # Também salvar como selected_plan para compatibilidade
                update_fields["plan_selected_at"] = datetime.utcnow().isoformat()
            if update_data.plan_name is not None:
                update_fields["plan_name"] = update_data.plan_name  # Corrigido de selected_plan_name para plan_name
            if update_data.plan_price is not None:
                update_fields["plan_price"] = update_data.plan_price
            if update_data.plan_features is not None:
                update_fields["plan_features"] = update_data.plan_features
            if update_data.is_custom_plan is not None:
                update_fields["is_custom_plan"] = update_data.is_custom_plan
            
            # Campos específicos para planos personalizados
            if update_data.custom_features is not None:
                update_fields["custom_features"] = update_data.custom_features
            if update_data.custom_plan_price is not None:
                update_fields["custom_plan_price"] = update_data.custom_plan_price
            
            # Campo para subdomínio do website
            if update_data.website_subdomain is not None:
                self.logger.info(f"Validando subdomínio: {update_data.website_subdomain}")
                # Validar se o subdomínio é único (não pode existir outro usuário com o mesmo subdomínio)
                if update_data.website_subdomain.strip():
                    self.logger.info("Verificando unicidade do subdomínio...")
                    existing_subdomain = await self.db.user_status.find_one({
                        "website_subdomain": update_data.website_subdomain,
                        "user_id": {"$ne": user_id}  # Excluir o usuário atual da busca
                    })
                    
                    if existing_subdomain:
                        self.logger.warning(f"Subdomínio já existe: {update_data.website_subdomain}")
                        raise HTTPException(
                            status_code=400, 
                            detail=f"Subdomínio '{update_data.website_subdomain}' já está em uso por outro usuário. Escolha um nome diferente."
                        )
                    
                    # Validar formato do subdomínio (apenas letras, números e hífens)
                    import re
                    if not re.match(r'^[a-z0-9-]+$', update_data.website_subdomain):
                        self.logger.warning(f"Formato de subdomínio inválido: {update_data.website_subdomain}")
                        raise HTTPException(
                            status_code=400,
                            detail="Subdomínio deve conter apenas letras minúsculas, números e hífens"
                        )
                    
                    # Validar comprimento (mínimo 3, máximo 63 caracteres)
                    if len(update_data.website_subdomain) < 3 or len(update_data.website_subdomain) > 63:
                        self.logger.warning(f"Comprimento de subdomínio inválido: {len(update_data.website_subdomain)}")
                        raise HTTPException(
                            status_code=400,
                            detail="Subdomínio deve ter entre 3 e 63 caracteres"
                        )
                    
                    # Não pode começar ou terminar com hífen
                    if update_data.website_subdomain.startswith('-') or update_data.website_subdomain.endswith('-'):
                        self.logger.warning(f"Subdomínio começa ou termina com hífen: {update_data.website_subdomain}")
                        raise HTTPException(
                            status_code=400,
                            detail="Subdomínio não pode começar ou terminar com hífen"
                        )
                    
                    self.logger.info("Subdomínio validado com sucesso")
                
                update_fields["website_subdomain"] = update_data.website_subdomain
            
            # Processar customizações do website
            if update_data.website_content is not None:
                update_fields["website_content"] = update_data.website_content
            
            update_fields["updated_at"] = datetime.utcnow().isoformat()
            
            self.logger.info(f"Campos para atualização: {update_fields}")
            
            # Atualizar no banco
            await self.db.user_status.update_one(
                {"user_id": user_id},
                {"$set": update_fields}
            )
            
            # Buscar status atualizado
            updated_status = await self.get_user_status(user_id)
            
            # Recalcular status e nível de acesso usando os campos diretamente
            new_status, new_level = self._calculate_status_and_level({
                "introduction_completed": updated_status.introduction_completed,
                "setup_completed": updated_status.setup_completed,
                "profile_completed": updated_status.profile_completed
            })
            
            # Se houve mudança, atualizar novamente
            if new_status != updated_status.status or new_level != updated_status.access_level:
                await self.db.user_status.update_one(
                    {"user_id": user_id},
                    {
                        "$set": {
                            "status": new_status,
                            "access_level": new_level,
                            "updated_at": datetime.utcnow().isoformat()
                        }
                    }
                )
                updated_status.status = new_status
                updated_status.access_level = new_level
            
            return updated_status
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar status do usuário {user_id}: {str(e)}", exc_info=True)
            raise HTTPException(status_code=500, detail="Erro ao atualizar status")

    def _calculate_status_and_level(self, status_data: Dict[str, Any]) -> tuple[UserStatus, UserAccessLevel]:
        """Calcula o status e nível de acesso baseado nas flags de conclusão"""
        introduction_completed = status_data.get("introduction_completed", False)
        setup_completed = status_data.get("setup_completed", False)
        profile_completed = status_data.get("profile_completed", False)
        
        # Determinar status
        if profile_completed and setup_completed and introduction_completed:
            status = UserStatus.COMPLETE
        elif setup_completed and introduction_completed:
            status = UserStatus.SETUP_COMPLETED
        elif introduction_completed:
            status = UserStatus.INTRODUCTION_COMPLETED
        else:
            status = UserStatus.NEW
        
        # Determinar nível de acesso
        if status == UserStatus.COMPLETE:
            level = UserAccessLevel.LEVEL_3
        elif status == UserStatus.SETUP_COMPLETED:
            level = UserAccessLevel.LEVEL_2
        elif status == UserStatus.INTRODUCTION_COMPLETED:
            level = UserAccessLevel.LEVEL_1
        else:
            level = UserAccessLevel.LEVEL_0
        
        return status, level

    async def select_template(self, user_id: str, template_id: str) -> UserStatusSchema:
        """Seleciona um template para o usuário"""
        try:
            # Validar template_id (pode ser kangcokor ou roma)
            valid_templates = ["kangcokor", "roma"]
            if template_id not in valid_templates:
                raise HTTPException(status_code=400, detail="Template inválido")
            
            # Atualizar status com template selecionado
            update_data = UpdateUserStatusRequest(
                selected_template=template_id,
                introduction_completed=True  # Marcar introdução como completa ao selecionar template
            )
            
            return await self.update_user_status(user_id, update_data)
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Erro ao selecionar template para usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao selecionar template")

    async def select_plan(self, user_id: str, plan_data: SelectPlanRequest) -> UserStatusSchema:
        """Seleciona um plano para o usuário"""
        try:
            # Validar dados do plano
            if not plan_data.plan_id or not plan_data.plan_name:
                raise HTTPException(status_code=400, detail="Dados do plano inválidos")
            
            if plan_data.base_price < 0 or plan_data.total_price < 0:
                raise HTTPException(status_code=400, detail="Preços inválidos")
            
            # Validação específica para planos personalizados
            if plan_data.plan_id == "custom":
                if not plan_data.additional_features or len(plan_data.additional_features) == 0:
                    raise HTTPException(status_code=400, detail="Plano personalizado deve ter pelo menos uma funcionalidade selecionada")
            
            # Criar objeto do plano selecionado
            selected_plan = {
                "plan_id": plan_data.plan_id,
                "plan_name": plan_data.plan_name,
                "base_price": plan_data.base_price,
                "total_price": plan_data.total_price,
                "features": [feature.dict() for feature in plan_data.features],
                "additional_features": plan_data.additional_features,
                "selected_at": datetime.utcnow().isoformat()
            }
            
            # Preparar dados de atualização
            update_fields = {
                "selected_plan": selected_plan,
                "setup_completed": True,  # Marcar setup como completo ao selecionar plano
                "plan_id": plan_data.plan_id,
                "plan_name": plan_data.plan_name,
                "plan_price": plan_data.total_price,
                "is_custom_plan": plan_data.plan_id == "custom"
            }
            
            # Se for plano personalizado, adicionar campos específicos
            if plan_data.plan_id == "custom":
                update_fields.update({
                    "custom_features": plan_data.additional_features,
                    "custom_plan_price": plan_data.total_price
                })
            
            # Atualizar status com plano selecionado
            update_data = UpdateUserStatusRequest(**update_fields)
            
            return await self.update_user_status(user_id, update_data)
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Erro ao selecionar plano para usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao selecionar plano")

    async def check_route_access(self, user_id: str, route: str) -> CheckAccessResponse:
        """Verifica se o usuário tem acesso a uma rota específica"""
        try:
            user_status = await self.get_user_status(user_id)
            
            # Definir níveis de acesso para rotas
            route_access_levels = {
                "/": UserAccessLevel.LEVEL_1,  # Início requer introdução completa
                "/appointments": UserAccessLevel.LEVEL_2,  # Agendamentos requer setup completo
                "/analytics": UserAccessLevel.LEVEL_2,  # Análises requer setup completo
                "/website": UserAccessLevel.LEVEL_3,  # Website requer usuário completo
                "/members": UserAccessLevel.LEVEL_3,  # Membros requer usuário completo
                "/profile": UserAccessLevel.LEVEL_3,  # Perfil requer usuário completo
                "/help": UserAccessLevel.LEVEL_3,  # Ajuda requer usuário completo
                "/settings": UserAccessLevel.LEVEL_3,  # Configurações requer usuário completo
            }
            
            required_level = route_access_levels.get(route, UserAccessLevel.LEVEL_0)
            has_access = self._compare_access_levels(user_status.access_level, required_level)
            
            if has_access:
                message = "Acesso permitido"
                details = None
            else:
                message = "Acesso negado"
                details = self._get_access_denied_message(user_status.access_level, required_level)
            
            return CheckAccessResponse(
                success=True,
                message=message,
                has_access=has_access,
                current_level=user_status.access_level,
                required_level=required_level,
                details=details
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar acesso para usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao verificar acesso")

    def _compare_access_levels(self, current: UserAccessLevel, required: UserAccessLevel) -> bool:
        """Compara níveis de acesso para determinar se o usuário tem permissão"""
        level_values = {
            UserAccessLevel.LEVEL_0: 0,
            UserAccessLevel.LEVEL_1: 1,
            UserAccessLevel.LEVEL_2: 2,
            UserAccessLevel.LEVEL_3: 3
        }
        
        return level_values[current] >= level_values[required]

    def _get_access_denied_message(self, current: UserAccessLevel, required: UserAccessLevel) -> str:
        """Retorna mensagem explicativa sobre por que o acesso foi negado"""
        if current == UserAccessLevel.LEVEL_0:
            return "Complete a introdução para acessar esta funcionalidade"
        elif current == UserAccessLevel.LEVEL_1:
            return "Complete o setup para acessar esta funcionalidade"
        elif current == UserAccessLevel.LEVEL_2:
            return "Complete seu perfil para acessar esta funcionalidade"
        else:
            return "Nível de acesso insuficiente"

    async def get_user_progress(self, user_id: str) -> Dict[str, Any]:
        """Retorna o progresso do usuário em formato resumido"""
        try:
            user_status = await self.get_user_status(user_id)
            
            return {
                "user_id": user_status.user_id,
                "status": user_status.status,
                "access_level": user_status.access_level,
                "progress": {
                    "introduction": user_status.introduction_completed,
                    "setup": user_status.setup_completed,
                    "profile": user_status.profile_completed,
                    "template_selected": user_status.selected_template is not None,
                    "plan_selected": user_status.selected_plan is not None
                },
                "selected_template": user_status.selected_template,
                "selected_plan": user_status.selected_plan,
                "next_step": self._get_next_step(user_status)
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao buscar progresso do usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao buscar progresso")

    def _get_next_step(self, user_status: UserStatusSchema) -> str:
        """Determina qual é o próximo passo para o usuário"""
        if not user_status.introduction_completed:
            return "Complete a introdução"
        elif not user_status.setup_completed:
            return "Complete o setup"
        elif not user_status.profile_completed:
            return "Complete seu perfil"
        else:
            return "Configuração completa"

    async def reset_user_status(self, user_id: str) -> UserStatusSchema:
        """Reseta o status do usuário para o estado inicial"""
        try:
            reset_data = {
                "status": "new",
                "access_level": "level_0",
                "introduction_completed": False,
                "setup_completed": False,
                "profile_completed": False,
                "selected_template": None,
                "template_selected_at": None,
                "selected_plan": None,
                "plan_selected_at": None,
                "introduction_completed_at": None,
                "setup_completed_at": None,
                "profile_completed_at": None,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            await self.db.user_status.update_one(
                {"user_id": user_id},
                {"$set": reset_data}
            )
            
            return await self.get_user_status(user_id)
            
        except Exception as e:
            self.logger.error(f"Erro ao resetar status do usuário {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erro ao resetar status")
