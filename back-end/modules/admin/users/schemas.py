from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal
from datetime import datetime

UserStatus = Literal["active", "inactive", "suspended"]
PlanType = Literal["free", "basic", "pro", "enterprise"]

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    domain: str
    plan: PlanType
    status: UserStatus
    createdAt: datetime
    lastLogin: Optional[datetime] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    domain: Optional[str] = None
    plan: Optional[PlanType] = None
    status: Optional[UserStatus] = None

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    domain: str
    plan: PlanType = "free"
    status: UserStatus = "active"
    password: str

class UserPasswordUpdate(BaseModel):
    password: str
