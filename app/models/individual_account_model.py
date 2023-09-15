import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
from app.utils import GUID


class IndividualAccountModel(Base):
    """
    Model representing a user individual account.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "individual_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id", name="individual_user_fkey"),
        nullable=False,
        unique=True,
        index=True,
    )
    first_name = sa.Column(sa.String, nullable=False)
    last_name = sa.Column(sa.String, nullable=False)
    date_of_birth = sa.Column(sa.DateTime(timezone=True))
    address = sa.Column(JSONB)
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
