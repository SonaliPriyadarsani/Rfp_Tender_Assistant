from pydantic import BaseModel, Field

class PlatformAdminLogin(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1)

class PlatformAdminResponse(BaseModel):
    id: int
    admin_name: str
    email: str
    is_active: bool

    model_config = {
        "from_attributes": True
    }

class PlatformAdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    admin: PlatformAdminResponse
