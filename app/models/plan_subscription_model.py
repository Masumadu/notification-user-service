import uuid
from datetime import datetime

import sqlalchemy as sa

from app.core.database import Base, get_db_session
from app.utils import GUID


class PlanSubscriptionModel(Base):
    __tablename__ = "plan_subscriptions"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    user_id = sa.Column(
        GUID,
        sa.ForeignKey("user_accounts.id", name="user_subscription_fkey"),
        nullable=False,
        index=True,
    )
    plan_id = sa.Column(GUID, nullable=True, index=True)
    plan_type = sa.Column(sa.String, nullable=False)
    service = sa.Column(sa.String, nullable=False)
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

    @classmethod
    def disable_expired_plan(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .filter(cls.expiration_date < datetime.utcnow())
                .update({"is_active": False})
            )
            db_session.commit()
        return result
