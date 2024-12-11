import uuid

import sqlalchemy as sa

from app.core.database import Base

from .base_model import BaseModel


class AdminAccountModel(Base, BaseModel):
    __tablename__ = "admin_accounts"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        sa.UUID,
        sa.ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    first_name = sa.Column(sa.String, nullable=False)
    last_name = sa.Column(sa.String, nullable=False)
