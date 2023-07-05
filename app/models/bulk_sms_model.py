import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class BulkSmsModel(Base):
    """
    Model representing bulk sms.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "bulk_sms"
    id = sa.Column(
        GUID,
        primary_key=True,
        nullable=False,
    )
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    sender_id = sa.Column(sa.String)
    sender = sa.Column(sa.DateTime(timezone=True), nullable=False, index=True)
    recipients = sa.Column(sa.String, nullable=False)
    group_id = sa.Column(GUID, index=True)
    content = sa.Column(sa.DateTime(timezone=True), nullable=False)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
