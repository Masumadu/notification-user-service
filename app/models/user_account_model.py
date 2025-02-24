import uuid

import sqlalchemy as sa
from quantum_notify_auth.constants import AccountRoleEnum, AccountStatusEnum
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session
from app.utils import pwd_context

from .account_role_model import AccountRoleModel
from .base_model import BaseModel
from .business_account_model import BusinessAccountModel
from .role_model import RoleModel


class UserAccountModel(Base, BaseModel):
    __tablename__ = "user_accounts"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    username = sa.Column(sa.String, unique=True, nullable=True)
    email = sa.Column(sa.String, nullable=True, unique=True, index=True)
    phone = sa.Column(sa.String, nullable=True, unique=True, index=True)
    _password = sa.Column("password", sa.String, nullable=True)
    password_expiry = sa.Column(sa.DateTime(timezone=True))
    temporal_password = sa.Column(sa.Boolean, nullable=False, default=False)
    avatar_id = sa.Column(sa.String, nullable=True)
    auth_provider_id = sa.Column(sa.String, nullable=True, unique=True)
    is_email_verified = sa.Column(sa.Boolean, nullable=False, default=False)
    is_phone_verified = sa.Column(sa.Boolean, nullable=False, default=False)
    is_default = sa.Column(sa.Boolean, nullable=False, default=False)
    api_key = sa.Column(sa.String, nullable=True)
    api_key_enabled = sa.Column(sa.Boolean, nullable=False, default=False)
    last_active = sa.Column(sa.DateTime(timezone=True), nullable=True)
    type = sa.Column(sa.String, nullable=False)
    comment = sa.Column(JSONB, nullable=True)
    security_token = sa.Column(sa.String, nullable=True)
    security_token_expiration = sa.Column(sa.DateTime(timezone=True), nullable=True)
    status = sa.Column(
        sa.String,
        default=AccountStatusEnum.inactive.value,
        nullable=False,
    )

    def __repr__(self):
        return f"UserAccount({self.email})"

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, value):
        self._password = pwd_context.hash(value)

    # noinspection PyMethodMayBeStatic
    def verify_password(self, plain_password):
        return pwd_context.verify(plain_password, self._password)

    @classmethod
    def get_default_super_admin_account(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .join(AccountRoleModel, cls.id == AccountRoleModel.user_id)
                .join(RoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(
                    cls.is_default == True,  # noqa
                    RoleModel.name == AccountRoleEnum.super_admin.value,  # noqa
                )
                .first()
            )
        return result

    @classmethod
    def get_super_admin_accounts(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .join(AccountRoleModel, cls.id == AccountRoleModel.user_account_id)
                .join(RoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(RoleModel.name == AccountRoleEnum.super_admin.value)
                .all()
            )
        return result

    # noinspection PyMethodMayBeStatic
    @classmethod
    def get_account(cls, account_id: str):
        with get_db_session() as db_session:
            return db_session.query(cls).filter(cls.id == account_id).first()

    @property
    def business(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(BusinessAccountModel)
                .filter(BusinessAccountModel.user_id == self.id)
                .first()
            )
        return result

    @property
    def role(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(RoleModel)
                .join(AccountRoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(AccountRoleModel.user_id == self.id)
                .first()
            )
        return result
