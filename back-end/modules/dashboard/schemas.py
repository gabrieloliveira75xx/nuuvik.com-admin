from pydantic import BaseModel, EmailStr, constr
from typing import Optional

class UserProfileUpdate(BaseModel):
    """
    Schema para atualização do perfil do usuário.
    """
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "first_name": "João",
                "last_name": "Silva",
                "phone": "11999999999",
                "email": "joao.silva@exemplo.com",
                "avatar": "https://res.cloudinary.com/xxx/image/upload/v123/users/abc/profile.jpg"
            }
        } 