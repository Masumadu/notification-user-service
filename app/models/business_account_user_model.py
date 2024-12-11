import uuid

import sqlalchemy as sa
from passlib.context import CryptContext

from app.core.database import Base, get_db_session

from .account_role_model import AccountRoleModel
from .base_model import BaseModel
from .role_model import RoleModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class BusinessAccountUserModel(Base, BaseModel):
    __tablename__ = "business_account_users"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        sa.UUID,
        sa.ForeignKey("user_accounts.id"),
        unique=True,
        index=True,
    )
    business_id = sa.Column(sa.UUID, sa.ForeignKey("business_accounts.id"), index=True)

    def __repr__(self):
        return f"BusinessAccountUser({self.business_id})"

    # noinspection PyMethodMayBeStatic
    @classmethod
    def get_account(cls, account_id: str):
        with get_db_session() as db_session:
            return db_session.query(cls).filter(cls.id == account_id).first()

    @property
    def role(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(RoleModel)
                .join(AccountRoleModel, AccountRoleModel.role_id == RoleModel.id)
                .filter(AccountRoleModel.business_user_id == self.id)
                .first()
            )
        return result
