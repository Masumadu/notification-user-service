import base64
import hashlib
import uuid
from typing import Tuple, Union

import sqlalchemy as sa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from passlib.context import CryptContext
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session
from app.core.exceptions import AppException
from app.enums import AccountRoleEnum, AccountStatusEnum, AccountTypeEnum
from app.utils import GUID

from .account_role_model import AccountRoleModel
from .admin_account_model import AdminAccountModel
from .business_account_model import BusinessAccountModel
from .individual_account_model import IndividualAccountModel
from .plan_subscription_model import PlanSubscriptionModel
from .role_model import RoleModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserAccountModel(Base):
    """
    Model representing a user account.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "user_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    username = sa.Column(sa.String, unique=True)
    email = sa.Column(sa.String, nullable=False, unique=True, index=True)
    phone = sa.Column(sa.String, nullable=False, unique=True, index=True)
    _password = sa.Column("password", sa.String, nullable=False)
    password_expiry = sa.Column(sa.DateTime(timezone=True))
    temporal_password = sa.Column(
        sa.Boolean, nullable=False, default=False, server_default="f"
    )
    avatar_id = sa.Column(sa.String)
    auth_provider_id = sa.Column(GUID, unique=True)
    is_verified = sa.Column(sa.Boolean, nullable=False, default=False)
    api_key = sa.Column(sa.String)
    api_key_enabled = sa.Column(sa.Boolean, default=False)
    last_active = sa.Column(sa.DateTime)
    type = sa.Column(sa.Enum(AccountTypeEnum, name="account_type"))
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

    def verify_apikey(self, plain_key, hash_key):
        return pwd_context.verify(plain_key, hash_key)

    def encrypt_string(self, plaintext) -> Tuple[bytes, bytes, str]:
        cipher = Cipher(
            algorithms.AES(key=self.generate_byte_string(size=16, string=plaintext)),
            modes.GCM(
                initialization_vector=self.generate_byte_string(
                    size=32, string=plaintext
                )
            ),
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(plaintext.encode()) + encryptor.finalize()
        ciphertext_base64 = base64.b64encode(ciphertext).decode()
        return ciphertext, encryptor.tag, ciphertext_base64

    # noinspection PyMethodMayBeStatic
    def generate_byte_string(self, size: int, string: str):
        input_bytes = string.encode("utf-8")
        # Calculate the SHA-256 hash of the input bytes
        sha256_hash = hashlib.sha256(input_bytes).digest()
        # Take the first n bytes of the SHA-256 hash as the IV
        return sha256_hash[:size]

    def get_profile(
        self,
    ) -> Union[IndividualAccountModel, BusinessAccountModel, AdminAccountModel]:
        if self.type == AccountTypeEnum.individual:
            return self.individual_profile()
        elif self.type == AccountTypeEnum.business:
            return self.business_profile()
        else:
            return self.admin_profile()

    def individual_profile(self) -> IndividualAccountModel:
        with get_db_session() as db_session:
            result = (
                db_session.query(IndividualAccountModel)
                .filter(IndividualAccountModel.user_id == self.id)
                .first()
            )
        return result

    def business_profile(self) -> BusinessAccountModel:
        with get_db_session() as db_session:
            result = (
                db_session.query(BusinessAccountModel)
                .filter(BusinessAccountModel.user_id == self.id)
                .first()
            )
        return result

    def admin_profile(self) -> AdminAccountModel:
        with get_db_session() as db_session:
            result = (
                db_session.query(AdminAccountModel)
                .filter(AdminAccountModel.user_id == self.id)
                .first()
            )
        return result

    @classmethod
    def get_super_admin_account(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .join(AccountRoleModel, cls.id == AccountRoleModel.user_id)
                .join(RoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(RoleModel.name == AccountRoleEnum.super_admin)
                .first()
            )
        return result

    # noinspection PyMethodMayBeStatic
    def get_account_roles(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(RoleModel)
                .join(AccountRoleModel, RoleModel.id == AccountRoleModel.role_id)
                .filter(AccountRoleModel.user_id == self.id)
                .all()
            )
        return result

    def get_subscription(self) -> PlanSubscriptionModel:
        with get_db_session() as db_session:
            result = (
                db_session.query(PlanSubscriptionModel)
                .filter(
                    sa.and_(
                        PlanSubscriptionModel.user_id == self.id,
                        PlanSubscriptionModel.is_active == True,  # noqa
                    )
                )
                .first()
            )
        return result
