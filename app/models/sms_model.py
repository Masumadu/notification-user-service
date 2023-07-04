import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class SmsModel(Base):
    """
    Model representing sms.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "sms"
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
    recipient = sa.Column(sa.String, nullable=False, index=True)
    content = sa.Column(sa.DateTime(timezone=True), nullable=False)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
