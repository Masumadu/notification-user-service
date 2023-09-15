import uuid

import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID


class PlanSubscriptionModel(Base):
    __tablename__ = "plan_subscriptions"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id", name="user_subscription_fkey"),
        nullable=False,
        unique=True,
        index=True,
    )
    sms_plan_id = sa.Column(GUID, index=True)
    email_plan_id = sa.Column(GUID, index=True)
    push_plan_id = sa.Column(GUID, index=True)
    is_daily = sa.Column(
        sa.Boolean,
        nullable=False,
        default=False,
    )
    is_monthly = sa.Column(sa.Boolean, default=False, nullable=False)
    is_yearly = sa.Column(sa.Boolean, default=False, nullable=False)
    is_active = sa.Column(sa.Boolean, default=False, nullable=False)
    effective_date = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    expiration_date = sa.Column(sa.DateTime(timezone=True))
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
