from pydantic import BaseModel, Field
from typing import List, Literal, Optional

PlanType = Literal["free", "basic", "pro", "enterprise"]

class PlanResponse(BaseModel):
    id: str
    name: str
    type: PlanType
    price: float
    features: List[str]
    maxUsers: int = Field(..., description="-1 para ilimitado")
    maxStorage: int = Field(..., description="Em GB, -1 para ilimitado")
    active: bool

class PlanCreate(BaseModel):
    name: str
    type: PlanType
    price: float
    features: List[str]
    maxUsers: int = -1
    maxStorage: int = -1
    active: bool = True

class PlanUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    features: Optional[List[str]] = None
    maxUsers: Optional[int] = None
    maxStorage: Optional[int] = None
    active: Optional[bool] = None
