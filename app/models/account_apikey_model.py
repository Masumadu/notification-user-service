import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class AccountApikeyModel(Base):
    """
    Model representing  account apikey.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "accounts_apikey"
    id = sa.Column(GUID, primary_key=True, nullable=False)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    key = sa.Column(sa.String, nullable=False, unique=True)
    enabled = sa.Column(sa.Boolean, nullable=False, default=False)
    created_by = sa.Column(GUID, nullable=False)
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
