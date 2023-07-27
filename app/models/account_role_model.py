import uuid

import sqlalchemy as sa

from app.core.database import Base, get_db_session
from app.enums import AccountRoleEnum
from app.utils import GUID

from .role_model import RoleModel
from .user_account_model import UserAccountModel


class AccountRoleModel(Base):
    __tablename__ = "account_roles"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID, sa.ForeignKey("user_accounts.id"), nullable=False, index=True
    )
    role_id = sa.Column(GUID, sa.ForeignKey("roles.id"), nullable=False, index=True)
    created_by = sa.Column(GUID)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    updated_by = sa.Column(sa.String)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
    __table_args__ = (sa.Index("account_role_index", "user_id", "role_id", unique=True),)

    def get_account(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(UserAccountModel)
                .filter(UserAccountModel.id == self.user_id)
                .first()
            )
        return result

    def get_role(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(RoleModel).filter(RoleModel.id == self.role_id).first()
            )
        return result

    @classmethod
    def get_account_roles(cls, user_id: str):
        with get_db_session() as db_session:
            result = (
                db_session.query(RoleModel)
                .join(cls, RoleModel.id == cls.role_id)
                .filter(cls.user_id == user_id)
                .all()
            )
        return result

    @classmethod
    def super_admin_account(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(UserAccountModel)
                .join(cls, UserAccountModel.id == cls.user_id)
                .join(RoleModel, cls.role_id == RoleModel.id)
                .filter(RoleModel.name == AccountRoleEnum.super_admin)
                .first()
            )
        return result
