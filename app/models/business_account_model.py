import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session
from app.utils import GUID

from .business_user_model import BusinessUserModel


class BusinessAccountModel(Base):
    __tablename__ = "business_accounts"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id"),
        unique=True,
        index=True,
    )
    legal_name = sa.Column(sa.String, nullable=False, unique=True, index=True)
    trade_name = sa.Column(sa.String, nullable=True, unique=True, index=True)
    office_address = sa.Column(sa.String, nullable=False)
    postal_address = sa.Column(sa.String, nullable=False)
    head_office_address = sa.Column(sa.String)
    telephone_numbers = sa.Column(JSONB, nullable=False)
    country_of_head_office = sa.Column(sa.String)
    email_addresses = sa.Column(JSONB, nullable=False)
    director_names = sa.Column(JSONB, nullable=False)
    contact_person = sa.Column(JSONB, nullable=False)
    business_nature = sa.Column(sa.String, nullable=False)
    regulatory_bodies = sa.Column(JSONB, nullable=False)
    created_by = sa.Column(GUID)
    created_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    approved = sa.Column(sa.Boolean, nullable=False, default=False)
    approved_by = sa.Column(GUID)
    approved_at = sa.Column(sa.DateTime(timezone=True))
    rejected = sa.Column(sa.Boolean, nullable=False, default=False)
    rejected_by = sa.Column(GUID)
    rejected_at = sa.Column(sa.DateTime(timezone=True))
    updated_by = sa.Column(GUID)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )

    @property
    def users(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(BusinessUserModel)
                .filter(BusinessUserModel.business_id == self.id)
                .all()
            )
        return result
