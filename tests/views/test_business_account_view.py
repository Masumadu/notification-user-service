from unittest import mock

import pytest

from app.api.api_v1.endpoints import business_account_base_url
from tests.base_test_case import BaseTestCase


class TestBusinessView(BaseTestCase):
    @pytest.mark.view
    def test_get_business_accounts(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{business_account_base_url}", headers=self.headers
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_business_users(self, test_app, mocker):
        with test_app as test_client:
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            response = test_client.get(
                f"{business_account_base_url}/{self.business_account_model.id}/user",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_business_admin(self, test_app, mocker):
        with test_app as test_client:
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            response = test_client.get(
                f"{business_account_base_url}/{self.business_account_model.id}/admin",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_register_business(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{business_account_base_url}/registration",
                headers=self.headers,
                json=self.business_account_test_data.register_business,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_request_business_registration(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{business_account_base_url}/registration/request",
                json=self.business_account_test_data.register_business,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_business_registration_approval(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{business_account_base_url}/registration/approval",
                json={
                    "business_id": str(self.business_account_model.id),
                    "approve": True,
                },
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_business(self, test_app):
        with test_app as test_client:
            self.business_account_repository.update_by_id(
                self.business_account_model.id,
                {"user_id": self.business_admin_account_model.id},
            )
            response = test_client.patch(
                f"{business_account_base_url}/{self.business_account_model.id}/update",
                json={"trade_name": "business"},
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    def test_create_admin_account(self, mock_create_user, test_app):
        with test_app as test_client:
            mock_create_user.side_effect = self.mock_keycloak_auth.create_user
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id, obj_in={"approved": True}
            )
            response = test_client.post(
                f"{business_account_base_url}/{self.business_account_model.id}/admin",
                json=self.business_account_test_data.register_admin_account,
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    def test_create_user_account(self, mock_create_user, test_app, mocker):
        with test_app as test_client:
            mock_create_user.side_effect = self.mock_keycloak_auth.create_user
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            response = test_client.post(
                f"{business_account_base_url}/{self.business_account_model.id}/user",
                json=self.business_account_test_data.register_user_account(),
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_verify_email(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{business_account_base_url}/{self.business_account_model.id}/account/verify-email",
                params={"token": self.access_token},
            )
        assert response.status_code == 200

    @pytest.mark.view
    def test_send_email_verification(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{business_account_base_url}/{self.business_account_model.id}/account/email-verification",
                headers=self.headers,
            )
        assert response.status_code == 200

    @pytest.mark.view
    def test_verify_phone(self, test_app):
        with test_app as test_client:
            test_client.post(
                f"{business_account_base_url}/account/otp",
                headers=self.headers,
                json={"phone": self.business_user_account_model.phone},
            )
            response = test_client.get(
                f"{business_account_base_url}/{self.business_account_model.id}/account/verify-phone",
                params={
                    "phone": self.business_user_account_model.phone,
                    "otp": self.random_choices(),
                },
            )
        assert response.status_code == 200

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.get_token")
    def test_account_login(self, mock_get_token, test_app):
        with test_app as test_client:
            mock_get_token.return_value = self.mock_keycloak_auth.get_token()
            response = test_client.post(
                f"{business_account_base_url}/account/login",
                json=self.business_account_test_data.account_login,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.refresh_token")
    def test_refresh_access_token(self, mock_refresh_token, test_app):
        mock_refresh_token.return_value = self.mock_keycloak_auth.refresh_token()
        with test_app as test_client:
            response = test_client.post(
                f"{business_account_base_url}/account/refresh-token",
                json={
                    "refresh_token": self.refresh_token,
                    "id": str(self.business_user_account_model.id),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_generate_api_key(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            response = test_client.patch(
                f"{business_account_base_url}/account/apikey/generate",
                headers=self.headers,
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
                f"{business_account_base_url}/account/apikey/{api_key.json().get('key')}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.v
    def test_toggle_api_key_status(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_admin_account_model.id)
                ),
            )
            test_client.patch(
                f"{business_account_base_url}/account/apikey/generate",
                headers=self.headers,
            )
            response = test_app.patch(
                f"{business_account_base_url}/account/apikey/toggle-status",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.change_password")
    def test_reset_temporal(self, mock_change_password, test_app):
        with test_app as test_client:
            self.user_account_repository.update_by_id(
                obj_id=str(self.business_admin_account_model.id),
                obj_in={"temporal_password": True},
            )
            mock_change_password.side_effect = self.mock_keycloak_auth.change_password
            response = test_client.post(
                f"{business_account_base_url}/account/password/reset-temporal",
                json=self.business_account_test_data.reset_temporal_password,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_reset_password_request(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{business_account_base_url}/account/password/reset-request",
                headers=self.headers,
                params={"email": self.business_user_account_model.email},
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.change_password")
    def test_reset_password(self, mock_change_password, test_app):
        with test_app as test_client:
            mock_change_password.return_value = self.mock_keycloak_auth.change_password()
            test_client.get(
                f"{business_account_base_url}/account/password/reset-request",
                headers=self.headers,
                params={"email": self.business_user_account_model.email},
            )
            otp_confirmation = test_client.post(
                f"{business_account_base_url}/account/otp/confirm",
                headers=self.headers,
                json={
                    "otp_code": self.random_choices(),
                    "id": str(self.business_user_account_model.id),
                },
            )
            response = test_client.post(
                f"{business_account_base_url}/account/password/reset",
                headers=self.headers,
                json={
                    "id": str(self.business_user_account_model.id),
                    "new_password": "String@2345",
                    "sec_code": otp_confirmation.json().get("sec_code"),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_change_password_request(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_user_account_model.id)
                ),
            )
            response = test_client.get(
                f"{business_account_base_url}/account/password/change-request",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.change_password")
    def test_change_password(self, mock_change_password, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.business_user_account_model.id)
                ),
            )
            mock_change_password.return_value = self.mock_keycloak_auth.change_password()
            test_client.post(
                f"{business_account_base_url}/account/otp",
                headers=self.headers,
                json={
                    "phone": self.business_user_account_model.phone,
                    "email": self.business_user_account_model.email,
                },
            )
            otp_confirmation = test_client.post(
                f"{business_account_base_url}/account/otp/confirm",
                headers=self.headers,
                json={
                    "otp_code": self.random_choices(),
                    "id": str(self.business_user_account_model.id),
                },
            )
            response = test_client.post(
                f"{business_account_base_url}/account/password/change",
                headers=self.headers,
                json={
                    "old_password": self.business_account_test_data.existing_business_user.get(
                        "password"
                    ),
                    "new_password": "String@9090",
                    "sec_code": otp_confirmation.json().get("sec_code"),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_deactivate_user_account(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
            response = test_client.delete(
                f"{business_account_base_url}/account/user/{self.business_user_account_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204

    @pytest.mark.view
    def test_deactivate_admin_account(self, test_app):
        with test_app as test_client:
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            response = test_client.delete(
                f"{business_account_base_url}/account/admin/{self.business_admin_account_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204

    @pytest.mark.view
    def test_send_one_time_password(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{business_account_base_url}/account/otp",
                json={"phone": self.business_user_account_model.phone},
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_confirm_one_time_password(self, test_app):
        with test_app as test_client:
            test_client.post(
                f"{business_account_base_url}/account/otp",
                json={"phone": self.business_user_account_model.phone},
            )
            response = test_client.post(
                f"{business_account_base_url}/account/otp/confirm",
                json={
                    "otp_code": self.random_choices(),
                    "id": str(self.business_user_account_model.id),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
