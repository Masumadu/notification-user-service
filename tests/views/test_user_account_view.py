from unittest import mock

import pytest

from app.api.api_v1.endpoints.user_account_view import account_base_url
from tests.base_test_case import BaseTestCase


class TestUserView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_accounts(self, test_app):
        response = test_app.get(f"{account_base_url}", headers=self.headers)
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_account(self, test_app):
        response = test_app.get(
            f"{account_base_url}/{self.individual_account_model.id}",
            headers=self.headers,
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    def test_register_user(self, mock_create_user, test_app):
        mock_create_user.return_value = self.mock_keycloak_auth.create_user()
        response = test_app.post(
            f"{account_base_url}/register",
            json=self.user_account_test_data.register_user,
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)
