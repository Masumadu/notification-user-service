import pytest

from app.api.api_v1.endpoints import (
    business_account_base_url,
    quantum_notify_auth_base_url,
)
from tests.base_test_case import BaseTestCase


class TestQuantumNotifyAuthView(BaseTestCase):
    @pytest.mark.view
    def test_get_account(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{quantum_notify_auth_base_url}/jwt/{self.business_admin_account_model.id}"
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_account_by_apikey(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            api_key = test_app.patch(
                f"{business_account_base_url}/account/apikey/generate",
                headers=self.headers,
            )
            response = test_client.get(
                f"{quantum_notify_auth_base_url}/apikey/{api_key.json().get('key')}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
