from unittest import mock

import pytest

from app import constants
from app.api.api_v1.endpoints import individual_account_base_url
from tests.base_test_case import BaseTestCase


class TestIndividualView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_accounts(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{individual_account_base_url}", headers=self.headers
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_account(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{individual_account_base_url}/{self.individual_account_model.id}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.create_user")
    def test_register_account(self, mock_create_user, test_app):
        with test_app as test_client:
            mock_create_user.return_value = self.mock_keycloak_auth.create_user()
            response = test_client.post(
                f"{individual_account_base_url}",
                json=self.individual_account_test_data.register_individual,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_verify_email(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{individual_account_base_url}/verify/email",
                params={"token": self.access_token},
            )
        assert response.status_code == 200

    @pytest.mark.view
    def test_verify_phone(self, test_app):
        with test_app as test_client:
            test_client.post(
                f"{individual_account_base_url}/otp",
                headers=self.headers,
                json={"phone": self.individual_account_model.phone},
            )
            response = test_client.get(
                f"{individual_account_base_url}/verify/phone",
                params={
                    "phone": self.individual_account_model.phone,
                    "otp": constants.MASTER_OTP_CODE[0],
                },
            )
        assert response.status_code == 200

    @pytest.mark.view
    def test_resend_verification_link(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.individual_account_model.id)
                ),
            )
            response = test_client.get(
                f"{individual_account_base_url}/verify/email/resend",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_profile(self, mocker, test_app):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.individual_account_model.id)
                ),
            )
            response = test_client.patch(
                f"{individual_account_base_url}/profile",
                headers=self.headers,
                json=self.individual_account_test_data.update_profile,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch(
        "app.services.object_storage_service.ObjectStorageService.pre_signed_get"
    )
    @mock.patch("app.services.object_storage_service.ObjectStorageService.upload")
    def test_setup_avatar(self, mock_object_upload, mock_object_get, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(
                    id=str(self.individual_account_model.id)
                ),
            )
            mock_object_upload.side_effect = self.mock_object_storage.upload
            mock_object_get.side_effect = self.mock_object_storage.pre_signed_get
            response = test_client.patch(
                url=f"{individual_account_base_url}/profile/avatar",
                headers=self.headers,
                files={"file": ("testing.jpg", "image/jpeg")},
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    @mock.patch("app.services.keycloak_service.KeycloakAuthService.get_token")
    def test_account_login(self, mock_get_token, test_app):
        with test_app as test_client:
            mock_get_token.return_value = self.mock_keycloak_auth.get_token()
            response = test_client.post(
                f"{individual_account_base_url}/login",
                json=self.individual_account_test_data.account_login,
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
                f"{individual_account_base_url}/refresh-token",
                json={
                    "refresh_token": self.refresh_token,
                    "id": str(self.individual_account_model.id),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_individual_account(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            response = test_client.get(
                f"{individual_account_base_url}/profile/info",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_generate_api_key(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            response = test_client.get(
                f"{individual_account_base_url}/api-key/generate",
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
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            api_key = test_app.get(
                f"{individual_account_base_url}/api-key/generate",
                headers=self.headers,
            )
            response = test_client.get(
                f"{individual_account_base_url}/api-key/{api_key.json().get('key')}/info",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_toggle_api_key_status(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            test_client.get(
                f"{individual_account_base_url}/api-key/generate",
                headers=self.headers,
            )
            response = test_app.get(
                f"{individual_account_base_url}/api-key/toggle-status",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_reset_password_request(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{individual_account_base_url}/password/reset-request",
                headers=self.headers,
                json={"phone": self.individual_account_model.phone},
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
            test_client.post(
                f"{individual_account_base_url}/password/reset-request",
                headers=self.headers,
                json={"phone": self.individual_account_model.phone},
            )
            otp_confirmation = test_client.post(
                f"{individual_account_base_url}/otp/confirm",
                headers=self.headers,
                json={
                    "otp_code": constants.MASTER_OTP_CODE[0],
                    "id": str(self.individual_account_model.id),
                },
            )
            response = test_client.post(
                f"{individual_account_base_url}/password/reset",
                headers=self.headers,
                json={
                    "id": str(self.individual_account_model.id),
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
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            response = test_client.get(
                f"{individual_account_base_url}/password/change-request",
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
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=self.individual_account_model.id),
            )
            mock_change_password.return_value = self.mock_keycloak_auth.change_password()
            test_client.post(
                f"{individual_account_base_url}/otp",
                headers=self.headers,
                json={
                    "phone": self.individual_account_model.phone,
                    "email": self.individual_account_model.email,
                },
            )
            otp_confirmation = test_client.post(
                f"{individual_account_base_url}/otp/confirm",
                headers=self.headers,
                json={
                    "otp_code": constants.MASTER_OTP_CODE[0],
                    "id": str(self.individual_account_model.id),
                },
            )
            response = test_client.post(
                f"{individual_account_base_url}/password/change",
                headers=self.headers,
                json={
                    "old_password": self.individual_account_test_data.existing_individual.get(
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
    def test_deactivate_account(self, test_app):
        with test_app as test_client:
            response = test_client.delete(
                f"{individual_account_base_url}",
                headers=self.headers,
            )
        assert response.status_code == 204

    @pytest.mark.view
    def test_send_one_time_password(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{individual_account_base_url}/otp",
                headers=self.headers,
                json={
                    "phone": self.individual_account_model.phone,
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_confirm_one_time_password(self, test_app):
        with test_app as test_client:
            test_client.post(
                f"{individual_account_base_url}/otp",
                headers=self.headers,
                json={
                    "phone": self.individual_account_model.phone,
                },
            )
            response = test_client.post(
                f"{individual_account_base_url}/otp/confirm",
                headers=self.headers,
                json={
                    "otp_code": constants.MASTER_OTP_CODE[0],
                    "id": str(self.individual_account_model.id),
                },
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
