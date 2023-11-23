import pytest

from app.api.api_v1.endpoints.plan_subscription_view import plan_subscription_base_url
from tests.base_test_case import BaseTestCase


class TestPlanSubscriptionView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_plan_subscriptions(self, test_app):
        response = test_app.get(f"{plan_subscription_base_url}", headers=self.headers)
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_plan_subscription(self, test_app):
        response = test_app.get(
            f"{plan_subscription_base_url}/{self.plan_subscription_model.user_id}",
            headers=self.headers,
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, list)

    @pytest.mark.view
    def test_subscribe(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(str(self.business_account_model.id)),
        )
        response = test_app.post(
            f"{plan_subscription_base_url}/subscribe",
            headers=self.headers,
            json=self.plan_subscription_test_data.create_plan_subscription_test_data,
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_unsubscribe(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(str(self.business_account_model.id)),
        )
        response = test_app.post(
            f"{plan_subscription_base_url}/unsubscribe/{self.plan_subscription_model.id}",
            headers=self.headers,
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)
