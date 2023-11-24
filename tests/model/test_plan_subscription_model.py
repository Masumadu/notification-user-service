import pytest

from app.models import PlanSubscriptionModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestPlanSubscriptionModels(BaseTestCase):
    @pytest.mark.model
    def test_plan_subscription_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(PlanSubscriptionModel).get(
                self.plan_subscription_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "plan_id")
        assert hasattr(result, "plan_type")
        assert hasattr(result, "service")
        assert hasattr(result, "is_active")
        assert hasattr(result, "effective_date")
        assert hasattr(result, "expiration_date")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")

    @pytest.mark.model
    def test_disable_expired_plan(self, test_app):
        PlanSubscriptionModel.disable_expired_plan()
        existing_plan = self.plan_subscription_repository.find_by_id(
            self.plan_subscription_model.id
        )
        assert not existing_plan.is_active
