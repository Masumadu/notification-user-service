import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import GUID


class UserAccountModel(Base):
    """
    Model representing a user account.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "user_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    email = sa.Column(sa.String, nullable=False, unique=True, index=True)
    phone = sa.Column(sa.String, nullable=False, unique=True, index=True)
    avatar = sa.Column(sa.String)
    status = sa.Column(
        sa.Enum(AccountStatusEnum, name="account_status"),
        default=AccountStatusEnum.inactive,
        nullable=False,
    )
    auth_provider_id = sa.Column(GUID, unique=True)
    is_verified = sa.Column(sa.Boolean, nullable=False, default=False)
    last_login = sa.Column(sa.DateTime)
    type = sa.Column(sa.Enum(AccountTypeEnum, name="account_type"))
    comment = sa.Column(JSONB)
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
    deleted_at = sa.Column(sa.DateTime)
