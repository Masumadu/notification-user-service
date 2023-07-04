import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
from app.enums import SmsStatusEnum
from app.utils import GUID


class SmsDeliveryReportModel(Base):
    """
    Model representing sms delivery report.

    :param Base: The base class for SQLAlchemy models.
    :type Base: sqlalchemy.ext.declarative.api.Base
    """

    __tablename__ = "sms_delivery_reports"
    id = sa.Column(
        GUID,
        primary_key=True,
        nullable=False,
    )
    sms_id = sa.Column(
        GUID,
        sa.ForeignKey("sms.id"),
    )
    bulk_sms_id = sa.Column(
        GUID,
        sa.ForeignKey("bulk_sms.id"),
    )
    provider = sa.Column(sa.String, nullable=False)
    status = sa.Column(
        sa.Enum(SmsStatusEnum, name="sms_status"),
        nullable=False,
    )
    retry_attempts = sa.Column(sa.Integer, nullable=False)
    total_sms_sent = sa.Column(sa.Integer)
    comment = sa.Column(JSONB)
    created_by = sa.Column(GUID, nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    updated_by = sa.Column(GUID)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
