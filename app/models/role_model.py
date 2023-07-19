import uuid

import sqlalchemy as sa

from app.core.database import Base
from app.enums import AccountRoleEnum
from app.utils import GUID


class RoleModel(Base):
    __tablename__ = "roles"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(
        sa.Enum(AccountRoleEnum, name="account_role"), nullable=False, unique=True
    )
    description = sa.Column(sa.String)
    created_by = sa.Column(GUID)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    updated_by = sa.Column(GUID)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime(timezone=True))
