import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ProjectAccountSchema(BaseModel):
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


class AddProjectSchema(BaseModel):
    name: str
    description: str


class UpdateProjectSchema(BaseModel):
    name: str = None
    description: str = None


class ProjectApiKeySchema(BaseModel):
    key: str


class ProjectApiKeyStatusSchema(BaseModel):
    enabled: bool
