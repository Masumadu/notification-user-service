import uuid

import sqlalchemy as sa
from sqlalchemy import Enum

from app.core.database import Base
from app.enums import SenderIdStatusEnum
from app.utils import GUID


class SmsSenderIdModel(Base):
    """
    Model representing an SMS sender ID.
    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "sms_sender_ids"

    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    key_icon = sa.Column(sa.String, nullable=False)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    sender = sa.Column(sa.String, nullable=False)
    status = sa.Column(
        Enum(SenderIdStatusEnum), nullable=False, default=SenderIdStatusEnum.pending
    )
    approve_at = sa.Column(sa.DateTime)
    approve_by = sa.Column(GUID)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime)
import uuid

import sqlalchemy as sa
from sqlalchemy import Enum

from app.core.database import Base
from app.enums import SenderIdStatusEnum
from app.utils import GUID


class SmsSenderIdModel(Base):
    """
    Model representing an SMS sender ID.
    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "sms_sender_ids"

    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    key_icon = sa.Column(sa.String, nullable=False)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    sender = sa.Column(sa.String, nullable=False)
    status = sa.Column(
        Enum(SenderIdStatusEnum), nullable=False, default=SenderIdStatusEnum.pending
    )
    approve_at = sa.Column(sa.DateTime)
    approve_by = sa.Column(GUID)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime)
