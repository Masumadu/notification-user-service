import uuid
from typing import Union

import sqlalchemy as sa
from passlib.context import CryptContext
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session
from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import GUID

from .business_account_model import BusinessAccountModel
from .individual_account_model import IndividualAccountModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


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
    password = sa.Column(sa.String, nullable=False)
    avatar = sa.Column(sa.String)
    auth_provider_id = sa.Column(GUID, unique=True)
    is_verified = sa.Column(sa.Boolean, nullable=False, default=False)
    api_key = sa.Column(sa.String)
    api_key_enabled = sa.Column(sa.Boolean, default=False)
    last_active = sa.Column(sa.DateTime)
    type = sa.Column(sa.Enum(AccountTypeEnum, name="account_type"))
    comment = sa.Column(JSONB)
    security = sa.Column(sa.String)
    security_token_expiration = sa.Column(sa.DateTime(timezone=True))
    status = sa.Column(
        sa.Enum(AccountStatusEnum, name="account_status"),
        default=AccountStatusEnum.inactive,
        nullable=False,
    )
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
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime)

    @property
    def hash_password(self):
        return self.password

    @hash_password.setter
    def hash_password(self, password):
        self.password = pwd_context.hash(password)

    # noinspection PyMethodMayBeStatic
    def verify_password(self, plain_password):
        return pwd_context.verify(plain_password, self.password)

    @property
    def hash_apikey(self):
        return self.api_key

    @hash_apikey.setter
    def hash_apikey(self, apikey):
        self.api_key = pwd_context.hash(apikey)

    # noinspection PyMethodMayBeStatic
    def verify_apikey(self, plain_apikey):
        return pwd_context.verify(plain_apikey, self.api_key)

    def get_profile(self) -> Union[IndividualAccountModel, BusinessAccountModel]:
        with get_db_session() as db_session:
            if self.type == AccountTypeEnum.individual:
                result = (
                    db_session.query(IndividualAccountModel)
                    .filter(IndividualAccountModel.user_id == self.id)
                    .first()
                )
            else:
                result = (
                    db_session.query(BusinessAccountModel)
                    .filter(BusinessAccountModel.user_id == self.id)
                    .first()
                )
        return result
