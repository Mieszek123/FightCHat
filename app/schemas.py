from datetime import datetime
import uuid

from fastapi_users import schemas
from pydantic import Field, SecretStr


class UserRead(schemas.BaseUser[uuid.UUID]):
    pass


class UserCreate(schemas.BaseUserCreate):
    pass


class UserUpdate(schemas.BaseUserUpdate):
    pass

class ChatRequest(schemas.BaseModel):
    model: str
    message: str = Field(min_length=1)

class ApiKeyCreate(schemas.BaseModel):
    provider: str
    key: SecretStr = Field(min_length=10)

class ApiKeyRead(schemas.BaseModel):
    id: uuid.UUID
    provider: str
    last4: str
    created_at: datetime