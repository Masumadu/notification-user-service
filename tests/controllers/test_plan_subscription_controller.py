import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import PlanSubscriptionModel
from tests.base_test_case import BaseTestCase


class TestPlanSubscriptionController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_plan_subscriptions(self, test_app):
        result = self.plan_subscription_controller.get_all_plan_subscriptions(
            page_params=Params(), query_params={}
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_plan_subscription(self, test_app):
        result = self.plan_subscription_controller.get_plan_subscription(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            obj_id=self.plan_subscription_model.user_id,
        )
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_subscribe(self, test_app):
        result = self.plan_subscription_controller.subscribe(
            auth_user=self.mock_decode_token(self.business_account_model.id),
            obj_data=self.plan_subscription_test_data.create_plan,
        )
        assert result
        assert isinstance(result, PlanSubscriptionModel)

    @pytest.mark.controller
    def test_subscribe_plan_exist(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.plan_subscription_controller.subscribe(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data=self.plan_subscription_test_data.existing_plan,
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_unsubscribe(self, test_app):
        result = self.plan_subscription_controller.unsubscribe(
            auth_user=self.mock_decode_token(self.business_account_model.id),
            subscription_id=self.plan_subscription_model.id,
        )
        assert result
        assert isinstance(result, PlanSubscriptionModel)
        assert not result.is_active
