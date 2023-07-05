import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class SmsGroupModel(Base):
    """
    Model representing an SMS group.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "sms_groups"

    id = sa.Column(GUID, primary_key=True, nullable=False)
    user_id = sa.Column(GUID, sa.ForeignKey("user_accounts.id"), nullable=False)
    name = sa.Column(sa.String, nullable=False)
    recipients = sa.Column(sa.String, nullable=False)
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
