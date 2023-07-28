import uuid

import pytest

from app.core.exceptions import AppException
from app.models import UserAccountModel
from tests.base_test_case import BaseTestCase


class TestAdminAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_account(self, test_app, caplog):
        result = self.admin_account_controller.get_account(
            obj_id=self.user_account_test_data.existing_admin.get("id")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_create_account(self, test_app, caplog):
        result = self.admin_account_controller.create_account(
            obj_data=self.user_account_test_data.register_user
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_login_account(self, test_app, caplog):
        result = self.admin_account_controller.login_account(
            obj_data=self.user_account_test_data.user_login
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_access_token(self, test_app, caplog):
        result = self.admin_account_controller.refresh_access_token(
            obj_data={
                "id": self.user_account_test_data.existing_admin.get("id"),
                "refresh_token": self.refresh_token,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_request(self, test_app, caplog):
        result = self.admin_account_controller.reset_password_request(
            obj_data={
                "id": self.user_account_test_data.existing_admin.get("id"),
                "temporal_password": "string",
            }
        )
        assert result

    @pytest.mark.controller
    def test_reset_account_password(self, test_app, caplog):
        self.admin_account_controller.reset_password_request(
            obj_data={
                "id": self.user_account_test_data.existing_admin.get("id"),
                "temporal_password": "string",
            }
        )
        result = self.admin_account_controller.reset_account_password(
            obj_data={
                "username": self.user_account_test_data.existing_admin.get("username"),
                "temporal_password": "string",
                "new_password": "1234",
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_account_password(self, test_app, caplog):
        result = self.admin_account_controller.change_account_password(
            auth_user=self.mock_decode_token(
                self.user_account_test_data.existing_admin.get("id")
            ),
            obj_data={
                "old_password": self.user_account_test_data.existing_admin.get(
                    "password"
                ),
                "new_password": "2335",
            },
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_update_account(self, test_app, caplog):
        result = self.admin_account_controller.update_account(
            obj_data=self.user_account_test_data.admin_account,
            auth_user=self.mock_decode_token(
                self.user_account_test_data.existing_admin.get("id")
            ),
        )
        assert result

    @pytest.mark.controller
    def test_deactivate_account(self, test_app, caplog):
        result = self.admin_account_controller.deactivate_account(
            auth_user=self.mock_decode_token(
                self.user_account_test_data.existing_admin.get("id")
            )
        )
        assert result is None

    @pytest.mark.controller
    def test_get_all_accounts(self, test_app, caplog):
        result = self.admin_account_controller.get_all_accounts()
        assert [result]

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.get_account(obj_id=uuid.uuid4())
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_login_admin_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as bad_request:
            self.admin_account_controller.login_account(
                obj_data=self.user_account_test_data.non_existing_user_login
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

    @pytest.mark.controller
    def test_login_user_invalid_credential_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as bad_request:
            self.admin_account_controller.login_account(
                obj_data={
                    "phone": self.individual_account_model.phone,
                    "password": "invalid",
                }
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

    @pytest.mark.controller
    def test_reset_password_request_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.reset_password_request(
                obj_data={"id": str(uuid.uuid4()), "temporal_password": "string"}
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_refresh_token_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.refresh_access_token(
                obj_data={
                    "id": str(uuid.uuid4()),
                    "refresh_token": self.refresh_token,
                }
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_change_password_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.change_account_password(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "old_password": self.user_account_test_data.existing_admin.get(
                        "password"
                    ),
                    "new_password": "2335",
                },
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.co
    def test_deactivate_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.deactivate_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_admin__account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.get_account(obj_id=str(uuid.uuid4()))
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message
