import uuid

import sqlalchemy as sa
from sqlalchemy.orm import relationship

from app.core.database import Base, get_db_session
from app.utils import GUID

from .role_model import RoleModel


class AccountRoleModel(Base):
    __tablename__ = "account_roles"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id", name="account_user_fkey"),
        nullable=False,
        index=True,
    )
    role_id = sa.Column(
        GUID,
        sa.ForeignKey("roles.id", name="account_role_fkey"),
        nullable=False,
        index=True,
    )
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
    role = relationship("RoleModel", backref="accounts", lazy="joined")
    __table_args__ = (sa.Index("account_role_index", "user_id", "role_id", unique=True),)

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
