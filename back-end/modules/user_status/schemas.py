from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserStatus(str, Enum):
    """Status do usuário no sistema"""
    NEW = "new"
    INTRODUCTION_COMPLETED = "introduction_completed"
    SETUP_COMPLETED = "setup_completed"
    COMPLETE = "complete"

class UserAccessLevel(str, Enum):
    """Níveis de acesso do usuário"""
    LEVEL_0 = "level_0"  # Apenas introdução
    LEVEL_1 = "level_1"  # Introdução + início
    LEVEL_2 = "level_2"  # Funcionalidades básicas
    LEVEL_3 = "level_3"  # Acesso total

class PlanFeature(BaseModel):
    id: str
    name: str
    description: str
    cost: float
    included: bool = False

class SelectedPlan(BaseModel):
    plan_id: str
    plan_name: str
    base_price: float
    total_price: float
    features: List[PlanFeature]
    additional_features: List[str] = []
    selected_at: str

class UserStatusSchema(BaseModel):
    """Schema para o status do usuário"""
    user_id: str = Field(..., description="ID do usuário")
    status: UserStatus = Field(..., description="Status atual do usuário")
    access_level: UserAccessLevel = Field(..., description="Nível de acesso atual")
    
    # Flags de conclusão
    introduction_completed: bool = Field(default=False, description="Introdução foi completada")
    setup_completed: bool = Field(default=False, description="Setup foi completado")
    profile_completed: bool = Field(default=False, description="Perfil foi completado")
    
    # Timestamps (aceitam tanto datetime quanto str)
    introduction_completed_at: Optional[str] = Field(None, description="Quando a introdução foi completada")
    setup_completed_at: Optional[str] = Field(None, description="Quando o setup foi completado")
    profile_completed_at: Optional[str] = Field(None, description="Quando o perfil foi completado")
    
    # Metadados
    selected_template: Optional[str] = Field(None, description="Template selecionado pelo usuário")
    template_selected_at: Optional[str] = Field(None, description="Quando o template foi selecionado")
    selected_plan: Optional[str] = Field(None, description="Plano selecionado pelo usuário (ID do plano)")
    plan_selected_at: Optional[str] = Field(None, description="Quando o plano foi selecionado")
    
    # Campos adicionais para planos
    plan_id: Optional[str] = Field(None, description="ID do plano selecionado")
    plan_name: Optional[str] = Field(None, description="Nome do plano selecionado")
    plan_price: Optional[float] = Field(None, description="Preço do plano selecionado")
    plan_features: Optional[List[str]] = Field(None, description="Features do plano selecionado")
    is_custom_plan: Optional[bool] = Field(None, description="Se é um plano personalizado")
    
    # Campos específicos para planos personalizados
    custom_features: Optional[List[str]] = Field(None, description="Funcionalidades selecionadas no plano personalizado")
    custom_plan_price: Optional[float] = Field(None, description="Preço total do plano personalizado")
    
    # Campo para subdomínio do website
    website_subdomain: Optional[str] = Field(None, description="Subdomínio configurado para o website")
    
    # Customizações do website (conteúdo editável)
    website_content: Optional[dict] = Field(None, description="Conteúdo customizado do website (título, hero, seções, etc)")
    
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Data de criação")
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Data da última atualização")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "507f1f77bcf86cd799439011",
                "status": "new",
                "access_level": "level_0",
                "introduction_completed": False,
                "setup_completed": False,
                "profile_completed": False,
                "selected_template": None,
                "template_selected_at": None,
                "selected_plan": None,
                "plan_selected_at": None,
                "custom_features": None,
                "custom_plan_price": None,
                "website_subdomain": None,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }

class UpdateUserStatusRequest(BaseModel):
    """Request para atualizar o status do usuário"""
    status: Optional[UserStatus] = Field(None, description="Status atual do usuário")
    access_level: Optional[UserAccessLevel] = Field(None, description="Nível de acesso atual")
    introduction_completed: Optional[bool] = Field(None, description="Marcar introdução como completa")
    setup_completed: Optional[bool] = Field(None, description="Marcar setup como completo")
    profile_completed: Optional[bool] = Field(None, description="Marcar perfil como completo")
    selected_template: Optional[str] = Field(None, description="Template selecionado pelo usuário")
    
    # Novos campos para planos
    plan_id: Optional[str] = Field(None, description="ID do plano selecionado")
    plan_name: Optional[str] = Field(None, description="Nome do plano selecionado")
    plan_price: Optional[float] = Field(None, description="Preço do plano selecionado")
    plan_features: Optional[List[str]] = Field(None, description="Funcionalidades do plano")
    is_custom_plan: Optional[bool] = Field(None, description="Se é um plano personalizado")
    
    # Campos específicos para planos personalizados
    custom_features: Optional[List[str]] = Field(None, description="Funcionalidades selecionadas no plano personalizado")
    custom_plan_price: Optional[float] = Field(None, description="Preço total do plano personalizado")
    
    # Campo para subdomínio do website
    website_subdomain: Optional[str] = Field(None, description="Subdomínio configurado para o website")
    
    # Customizações do website
    website_content: Optional[dict] = Field(None, description="Conteúdo customizado do website")

    class Config:
        json_schema_extra = {
            "example": {
                "introduction_completed": True
            }
        }

class UserStatusResponse(BaseModel):
    """Response com o status atualizado do usuário"""
    success: bool = Field(..., description="Operação foi bem-sucedida")
    message: str = Field(..., description="Mensagem de resposta")
    data: Optional[UserStatusSchema] = Field(None, description="Dados do status do usuário")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Status atualizado com sucesso",
                "data": {
                    "user_id": "507f1f77bcf86cd799439011",
                    "status": "introduction_completed",
                    "access_level": "level_1",
                    "introduction_completed": True,
                    "setup_completed": False,
                    "profile_completed": False,
                    "selected_template": "507f1f77bcf86cd799439011",
                    "template_selected_at": "2024-01-01T00:00:00Z",
                    "selected_plan": {
                        "plan_id": "507f1f77bcf86cd799439011",
                        "plan_name": "Plano Premium",
                        "base_price": 100.0,
                        "total_price": 150.0,
                        "features": [{"id": "feature1", "name": "Funcionalidade A", "description": "Descrição A", "cost": 50.0, "included": True}],
                        "additional_features": ["Funcionalidade B"],
                        "selected_at": "2024-01-01T00:00:00Z"
                    },
                    "plan_selected_at": "2024-01-01T00:00:00Z"
                }
            }
        }

class CheckAccessRequest(BaseModel):
    """Request para verificar acesso a uma rota"""
    route: str = Field(..., description="Rota que o usuário está tentando acessar")
    required_level: UserAccessLevel = Field(..., description="Nível de acesso necessário")
    
    class Config:
        json_schema_extra = {
            "example": {
                "route": "/appointments"
            }
        }

class CheckAccessResponse(BaseModel):
    """Response para verificação de acesso"""
    success: bool = Field(..., description="Operação foi bem-sucedida")
    message: str = Field(..., description="Mensagem de resposta")
    has_access: bool = Field(..., description="Usuário tem acesso à rota")
    current_level: UserAccessLevel = Field(..., description="Nível atual do usuário")
    required_level: UserAccessLevel = Field(..., description="Nível de acesso necessário")
    details: Optional[str] = Field(None, description="Detalhes adicionais sobre o acesso")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "message": "Acesso negado",
                "has_access": False,
                "current_level": "level_0",
                "required_level": "level_2",
                "details": "Complete a introdução para acessar esta funcionalidade"
            }
        }

class SelectTemplateRequest(BaseModel):
    """Request para selecionar um template"""
    template_id: str = Field(..., description="ID do template a ser selecionado")
    
    class Config:
        json_schema_extra = {
            "example": {
                "template_id": "507f1f77bcf86cd799439011"
            }
        }

class SelectTemplateResponse(BaseModel):
    """Response para a confirmação da seleção de template"""
    success: bool = Field(..., description="Operação foi bem-sucedida")
    message: str = Field(..., description="Mensagem de resposta")
    data: Optional[UserStatusSchema] = Field(None, description="Dados do status do usuário após a seleção")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Template selecionado com sucesso",
                "data": {
                    "user_id": "507f1f77bcf86cd799439011",
                    "status": "introduction_completed",
                    "access_level": "level_1",
                    "introduction_completed": True,
                    "setup_completed": False,
                    "profile_completed": False,
                    "selected_template": "507f1f77bcf86cd799439011",
                    "template_selected_at": "2024-01-01T00:00:00Z"
                }
            }
        }

class SelectPlanRequest(BaseModel):
    plan_id: str
    plan_name: str
    base_price: float
    total_price: float
    features: List[PlanFeature]
    additional_features: List[str] = []

class SelectPlanResponse(BaseModel):
    success: bool
    message: str
    data: Optional[UserStatusSchema] = None
