import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
from app.utils import GUID


class BusinessAccountModel(Base):
    """
    Model representing a user business account.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "business_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    bus_name = sa.Column(sa.String, nullable=False, unique=True, index=True)
    bus_email = sa.Column(sa.String, nullable=False, unique=True, index=True)
    bus_phone = sa.Column(sa.String, nullable=False, unique=True)
    bus_category = sa.Column(sa.String)
    bus_address = sa.Column(JSONB)
    bus_cert = sa.Column(sa.String)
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
