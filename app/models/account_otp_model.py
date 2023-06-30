import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class AccountOTPModel(Base):
    """
    Model representing  accounts otp.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "accounts_otp"
    id = sa.Column(GUID, primary_key=True, nullable=False)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    otp_code = sa.Column(sa.String)
    otp_code_expiration = sa.Column(sa.DateTime(timezone=True))
    sec_token = sa.Column(sa.String)
    sec_token_expiration = sa.Column(sa.DateTime(timezone=True))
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
