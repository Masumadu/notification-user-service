import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
from app.utils import GUID


class ObjectStorageLogModel(Base):
    __tablename__ = "object_storage_logs"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id", name="user_object_fkey"),
        nullable=False,
        index=True,
    )
    bucket = sa.Column(sa.String, nullable=False)
    key = sa.Column(sa.String, nullable=False, unique=True, index=True)
    name = sa.Column(sa.String, nullable=False)
    description = sa.Column(sa.String, nullable=False)
    content_type = sa.Column(sa.String, nullable=False)
    meta_data = sa.Column(JSONB)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    created_by = sa.Column(GUID, nullable=False)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
    updated_by = sa.Column(GUID, nullable=False)
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)
    deleted_at = sa.Column(sa.DateTime)
    deleted_by = sa.Column(GUID)
