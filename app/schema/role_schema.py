import uuid
from datetime import datetime
from typing import Optional, Union

from pydantic import BaseModel
from quantum_notify_auth.constants import AccountRoleEnum


class RoleSchema(BaseModel):
    id: uuid.UUID
    name: AccountRoleEnum
    description: Optional[str]
    created_by: Optional[uuid.UUID]
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        from_attributes = True


class CreateRoleSchema(BaseModel):
    name: str
    description: Union[str, None]


class AssignAccountRoleSchema(BaseModel):
    user_id: uuid.UUID
    role_id: uuid.UUID


class AccountRoleSchema(BaseModel):
    role: RoleSchema

    class Config:
        from_attributes = True
