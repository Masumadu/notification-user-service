import uuid

import sqlalchemy as sa

from app.core.database import Base

from .base_model import BaseModel


class SystemAccountModel(Base, BaseModel):
    __tablename__ = "system_accounts"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        sa.UUID,
        sa.ForeignKey("user_accounts.id"),
        unique=True,
        index=True,
    )
    name = sa.Column(sa.String, nullable=False)
    description = sa.Column(sa.String, nullable=True)
