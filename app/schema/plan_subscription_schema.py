import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class PlanSubscriptionSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    sms_plan_id: Optional[uuid.UUID]
    email_plan_id: Optional[uuid.UUID]
    push_plan_id: Optional[uuid.UUID]
    is_daily: bool
    is_monthly: bool
    is_yearly: bool
    is_active: bool
    effective_date: Optional[datetime]
    expiration_date: Optional[datetime]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime

    class Config:
        orm_mode = True


class CreatePlanSubscriptionSchema(BaseModel):
    sms_plan_id: Optional[uuid.UUID]
    email_plan_id: Optional[uuid.UUID]
    push_plan_id: Optional[uuid.UUID]
