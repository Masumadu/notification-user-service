import uuid

import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class SystemAccountModel(Base):
    __tablename__ = "system_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(sa.String, nullable=False)
    description = sa.Column(sa.String, nullable=True)
    type = sa.Column(sa.String, nullable=False)
    api_key = sa.Column(sa.String)
    api_key_enabled = sa.Column(sa.Boolean, nullable=False, default=False)
    is_active = sa.Column(sa.Boolean, nullable=False)
    last_active = sa.Column(sa.DateTime)
    status = sa.Column(sa.String, nullable=False)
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
    deleted_at = sa.Column(sa.DateTime)
