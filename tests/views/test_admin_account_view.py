from unittest import mock

import pytest

from app.api.api_v1.endpoints.admin_account_view import admin_base_url
from tests.base_test_case import BaseTestCase


class TestAdminAccountView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_accounts(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.util.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            response = test_client.get(f"{admin_base_url}", headers=self.headers)
            response_data = response.json()
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_account(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            response = test_client.get(
                f"{admin_base_url}/{str(self.user_account_test_data.existing_admin.get('id'))}",
                headers=self.headers,
            )
            response_data = response.json()
        print(response_data)
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    def test_create_account(self, mock_create_user, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            mock_create_user.return_value = self.mock_keycloak_auth.create_user()
            self.role_repository.update_by_id(
                obj_id=self.role_model.id, obj_in={"name": "admin"}
            )
            response = test_client.post(
                f"{admin_base_url}",
                headers=self.headers,
                json=self.user_account_test_data.register_admin,
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 201
            assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.get_token")
    def test_login_account(self, mock_get_token, test_app):
        with test_app as test_client:
            mock_get_token.return_value = self.mock_keycloak_auth.get_token()
            response = test_client.post(
                f"{admin_base_url}/login",
                json=self.user_account_test_data.login_admin,
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.refresh_token")
    def test_refresh_access_token(self, mock_refresh_token, test_app):
        with test_app as test_client:
            mock_refresh_token.return_value = self.mock_keycloak_auth.refresh_token()
            response = test_client.post(
                f"{admin_base_url}/refresh-token",
                json={
                    "refresh_token": self.refresh_token,
                    "id": str(self.admin_account_model.id),
                },
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_account(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            response = test_client.patch(
                f"{admin_base_url}",
                headers=self.headers,
                json={
                    "first_name": "string",
                    "last_name": "string",
                    "other_email": "user@example.com",
                    "other_phone": "0249000004",
                },
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_reset_password_request(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            response = test_client.post(
                f"{admin_base_url}/password/reset-request",
                headers=self.headers,
                json={
                    "id": str(self.admin_account_model.id),
                    "temporal_password": "String@12345",
                },
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.get_token")
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.change_password")
    def test_reset_password(
        self, mock_get_token, mock_create_user, mock_change_password, test_app, mocker
    ):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            mock_get_token.return_value = self.mock_keycloak_auth.get_token()
            mock_create_user.return_value = self.mock_keycloak_auth.create_user()
            mock_change_password.return_value = self.mock_keycloak_auth.change_password()

            test_client.post(
                f"{admin_base_url}/password/reset-request",
                headers=self.headers,
                json={
                    "id": str(self.admin_account_model.id),
                    "temporal_password": "String@12345",
                },
            )
            response = test_client.post(
                f"{admin_base_url}/password/reset",
                headers=self.headers,
                json={
                    "username": str(self.admin_account_model.username),
                    "temporal_password": "String@12345",
                    "new_password": "String@123456",
                },
            )

            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.get_token")
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.change_password")
    def test_change_password(
        self, mock_get_token, mock_change_password, test_app, mocker
    ):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            mock_get_token.return_value = self.mock_keycloak_auth.get_token()
            mock_change_password.return_value = self.mock_keycloak_auth.change_password()

            response = test_client.post(
                f"{admin_base_url}/password/change",
                headers=self.headers,
                json={"old_password": "String@12345", "new_password": "String@2458"},
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_deactivate_account(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(str(self.admin_account_model.id)),
            )
            response = test_client.delete(
                f"{admin_base_url}",
                headers=self.headers,
            )
            assert response.status_code == 204
