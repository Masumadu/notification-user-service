import uuid

import sqlalchemy as sa
from sqlalchemy.orm import relationship

from app.core.database import Base, get_db_session

from .base_model import BaseModel


class AccountRoleModel(Base, BaseModel):
    __tablename__ = "user_account_roles"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(sa.UUID, sa.ForeignKey("user_accounts.id"), index=True)
    role_id = sa.Column(sa.UUID, sa.ForeignKey("roles.id"), nullable=False, index=True)
    role = relationship("RoleModel", backref="accounts", lazy="joined")
    __table_args__ = (sa.Index("account_role_index", "user_id", "role_id", unique=True),)

    @classmethod
    def get_account_role(cls, user_id: str):
        with get_db_session() as db_session:
            result = db_session.query(cls).filter(cls.user_id == user_id).first()
        return result
