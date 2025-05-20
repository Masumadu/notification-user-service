import uuid

import sqlalchemy as sa
from passlib.context import CryptContext

from app.core.database import Base, get_db_session

from .base_model import BaseModel
from .user_account_model import UserAccountModel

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
    def data(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(UserAccountModel)
                .filter(BusinessAccountUserModel.user_id == UserAccountModel.id)
                .first()
            )
        return result
