import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SystemAccountSchema(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    type: str
    api_key_enabled: bool
    last_active: Optional[datetime]
    status: str
    created_by: Optional[uuid.UUID]
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        from_attributes = True


class AddSystemSchema(BaseModel):
    name: str
    description: str


class UpdateSystemSchema(BaseModel):
    name: str = None
    description: str = None


class SystemApiKeySchema(BaseModel):
    key: str


class SystemApiKeyStatusSchema(BaseModel):
    enabled: bool
