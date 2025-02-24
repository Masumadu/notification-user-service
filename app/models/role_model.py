import uuid

import sqlalchemy as sa
from quantum_notify_auth.constants import AccountRoleEnum

from app.core.database import Base, get_db_session

from .base_model import BaseModel


class RoleModel(Base, BaseModel):
    __tablename__ = "roles"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(sa.String, nullable=False, unique=True)
    description = sa.Column(sa.String)

    @classmethod
    def get_super_admin_role(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .filter(RoleModel.name == AccountRoleEnum.super_admin.value)
                .first()
            )
        return result
