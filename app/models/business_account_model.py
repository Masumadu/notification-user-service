import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session

from .base_model import BaseModel
from .business_account_user_model import BusinessAccountUserModel


class BusinessAccountModel(Base, BaseModel):
    __tablename__ = "business_accounts"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        sa.UUID,
        sa.ForeignKey("user_accounts.id"),
        unique=True,
        index=True,
    )
    legal_name = sa.Column(sa.String, nullable=False, unique=True, index=True)
    trade_name = sa.Column(sa.String, nullable=True, unique=True, index=True)
    office_address = sa.Column(sa.String, nullable=False)
    postal_address = sa.Column(sa.String, nullable=False)
    head_office_address = sa.Column(sa.String, nullable=True)
    telephone_numbers = sa.Column(JSONB, nullable=False)
    country_of_head_office = sa.Column(sa.String, nullable=True)
    email_addresses = sa.Column(JSONB, nullable=False)
    director_names = sa.Column(JSONB, nullable=False)
    contact_person = sa.Column(JSONB, nullable=False)
    business_nature = sa.Column(sa.String, nullable=False)
    regulatory_bodies = sa.Column(JSONB, nullable=False)
    approved = sa.Column(sa.Boolean, nullable=False, default=False)
    approved_by = sa.Column(sa.String, nullable=True)
    approved_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    rejected = sa.Column(sa.Boolean, nullable=False, default=False)
    rejected_by = sa.Column(sa.String, nullable=True)
    rejected_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    @property
    def users(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(BusinessAccountUserModel)
                .filter(BusinessAccountUserModel.business_id == self.id)
                .all()
            )
        return result
