import uuid

import pytest
from fastapi_pagination import Page

from app.core.exceptions import AppException
from app.models import PlanSubscriptionModel
from app.utils import Params
from tests.base_test_case import BaseTestCase


class TestPlanSubscriptionController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_plan_subscriptions(self, test_app, caplog):
        result = self.plan_subscription_controller.get_all_plan_subscriptions(
            page_params=Params()
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_plan_subscription(self, test_app, caplog):
        result = self.plan_subscription_controller.get_plan_subscription(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            obj_id=self.plan_subscription_model.id,
        )
        assert result
        assert isinstance(result, PlanSubscriptionModel)

    @pytest.mark.controller
    def test_activate_plan_subscription(self, test_app, caplog):
        result = self.plan_subscription_controller.activate_plan_subscription(
            auth_user=self.mock_decode_token(self.business_account_model.id),
            obj_data=self.plan_subscription_test_data.create_plan_subscription_test_data,
        )
        assert result
        assert isinstance(result, PlanSubscriptionModel)

    @pytest.mark.controller
    def test_get_plan_subscription_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.plan_subscription_controller.get_plan_subscription(
                auth_user=self.mock_decode_token(str(uuid.uuid4())), obj_id=uuid.uuid4()
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message
