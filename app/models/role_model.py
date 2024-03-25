import uuid

import sqlalchemy as sa
from quantum_notify_auth.util import AccountRoleEnum

from app.core.database import Base, get_db_session
from app.utils import GUID


class RoleModel(Base):
    __tablename__ = "roles"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(
        sa.Enum(AccountRoleEnum, name="account_role"), nullable=False, unique=True
    )
    description = sa.Column(sa.String)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    updated_by = sa.Column(GUID, nullable=False)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime(timezone=True))

    @classmethod
    def get_super_admin_role(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .filter(RoleModel.name == AccountRoleEnum.super_admin)
                .first()
            )
        return result
