from app.core.repository import SQLBaseRepository
from app.models import PlanSubscriptionModel


class PlanSubscriptionRepository(SQLBaseRepository):
    model = PlanSubscriptionModel
