import uuid
from datetime import datetime
from typing import Optional, Union

from pydantic import BaseModel


class RoleSchema(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    created_by: Optional[uuid.UUID]
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class CreateRoleSchema(BaseModel):
    name: str
    description: Union[str, None]


class AccountRoleSchema(BaseModel):
    user_id: str
    role_id: str
