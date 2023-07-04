import sqlalchemy as sa
from passlib.context import CryptContext

from app.core.database import Base
from app.utils import GUID

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AccountLoginModel(Base):
    """
    Model representing  accounts login.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "accounts_login"
    id = sa.Column(GUID, primary_key=True, nullable=False)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, unique=True, index=True
    )
    password = sa.Column(sa.String, nullable=False)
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

    @property
    def hash_password(self):
        return self.password

    @hash_password.setter
    def hash_password(self, password):
        self.password = pwd_context.hash(password)

    # noinspection PyMethodMayBeStatic
    def verify_password(self, plain_password):
        return pwd_context.verify(plain_password, self.password)
