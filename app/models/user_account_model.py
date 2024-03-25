import uuid

import sqlalchemy as sa
from passlib.context import CryptContext
from quantum_notify_auth.util import AccountRoleEnum, AccountStatusEnum, AccountTypeEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base, get_db_session
from app.core.exceptions import AppException
from app.utils import GUID

from .account_role_model import AccountRoleModel
from .role_model import RoleModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserAccountModel(Base):
    __tablename__ = "user_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    username = sa.Column(sa.String, unique=True)
    email = sa.Column(sa.String, nullable=False, unique=True, index=True)
    phone = sa.Column(sa.String, nullable=False, unique=True, index=True)
    _password = sa.Column("password", sa.String, nullable=False)
    password_expiry = sa.Column(sa.DateTime(timezone=True))
    temporal_password = sa.Column(sa.Boolean, nullable=False, default=False)
    avatar_id = sa.Column(sa.String)
    auth_provider_id = sa.Column(GUID, unique=True)
    is_email_verified = sa.Column(sa.Boolean, default=False)
    is_phone_verified = sa.Column(sa.Boolean, default=False)
    is_default = sa.Column(sa.Boolean, default=False)
    api_key = sa.Column(sa.String)
    api_key_enabled = sa.Column(sa.Boolean, nullable=False, default=False)
    last_active = sa.Column(sa.DateTime)
    type = sa.Column(sa.Enum(AccountTypeEnum, name="account_type"), nullable=False)
    comment = sa.Column(JSONB)
    security_token = sa.Column(sa.String)
    security_token_expiration = sa.Column(sa.DateTime(timezone=True))
    status = sa.Column(
        sa.Enum(AccountStatusEnum, name="account_status"),
        default=AccountStatusEnum.inactive,
        nullable=False,
    )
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
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)
    deleted_by = sa.Column(GUID)
    deleted_at = sa.Column(sa.DateTime)
    personal_profile = relationship(
        "IndividualAccountModel", backref="account", lazy="joined", uselist=False
    )
    business_profile = relationship(
        "BusinessAccountModel", backref="admin", lazy="joined", uselist=False
    )
    admin_profile = relationship(
        "AdminAccountModel", backref="account", lazy="joined", uselist=False
    )
    account_role = relationship(
        "AccountRoleModel", backref="account", lazy="joined", uselist=False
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
    def hash_apikey(cls, value: str):
        try:
            return pwd_context.hash(value, salt=cls.gen_salt(value))
        except Exception:
            raise AppException.BadRequestException(error_message="api key invalid")

    @classmethod
    def gen_salt(cls, value: str):
        salt = "".join(char for char in value if char not in ["-", "_"])
        return f"{salt[-21:]}e"

    @classmethod
    def get_default_super_admin_account(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .join(AccountRoleModel, cls.id == AccountRoleModel.user_account_id)
                .join(RoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(
                    cls.is_default == True,  # noqa
                    RoleModel.name == AccountRoleEnum.super_admin,  # noqa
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
                .filter(RoleModel.name == AccountRoleEnum.super_admin)
                .all()
            )
        return result

    # noinspection PyMethodMayBeStatic
    @classmethod
    def get_account(cls, account_id: str):
        with get_db_session() as db_session:
            return db_session.query(cls).filter(cls.id == account_id).first()
