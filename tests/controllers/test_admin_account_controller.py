import uuid

import pytest

from app.core.exceptions import AppException
from app.models import AdminAccountModel, UserAccountModel
from app.utils import Params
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
                "temporal_password": "String@1234",
            }
        )
        assert result

    @pytest.mark.controller
    def test_reset_account_password(self, test_app, caplog):
        self.admin_account_controller.reset_password_request(
            obj_data={
                "id": self.user_account_test_data.existing_admin.get("id"),
                "temporal_password": self.user_account_test_data.existing_admin.get(
                    "password"
                ),
            }
        )
        result = self.admin_account_controller.reset_account_password(
            obj_data={
                "username": self.user_account_test_data.existing_admin.get("username"),
                "temporal_password": self.user_account_test_data.existing_admin.get(
                    "password"
                ),
                "new_password": "String@12345",
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_account_password_user_not_found_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.reset_account_password(
                obj_data={
                    "username": "username",
                    "temporal_password": "String@3841",
                }
            )

        assert not_found.value.status_code == 404
        assert "user account" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_account_password_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as not_found:
            self.admin_account_controller.reset_account_password(
                obj_data={
                    "id": self.user_account_test_data.existing_admin.get("id"),
                    "temporal_password": "String!2344",
                }
            )

            self.admin_account_controller.reset_account_password(
                obj_data={
                    "username": self.user_account_test_data.existing_admin.get(
                        "username"
                    ),
                    "temporal_password": "String@1245",
                    "new_password": "String@1234",
                }
            )
        assert not_found.value.status_code == 400
        assert "temporal password not available" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_password_invalid_password_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as bad_request:
            self.admin_account_controller.reset_password_request(
                obj_data={
                    "id": self.user_account_test_data.existing_admin.get("id"),
                    "temporal_password": "String!2456",
                }
            )

            self.admin_account_controller.reset_account_password(
                obj_data={
                    "username": self.user_account_test_data.existing_admin.get(
                        "username"
                    ),
                    "temporal_password": "Stirng@1245",
                    "new_password": "String@1234",
                }
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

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
                "new_password": "String@2335",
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
        assert isinstance(result, AdminAccountModel)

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
        result = self.admin_account_controller.get_all_accounts(page_params=Params())

        assert result
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.get_account(obj_id=str(uuid.uuid4()))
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
                obj_data={"id": str(uuid.uuid4()), "temporal_password": "String@23384"}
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
                    "new_password": "String@2335",
                },
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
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

    @pytest.mark.controller
    def test_change_password_invalid_old_password_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as invalid_password:
            self.admin_account_controller.change_account_password(
                auth_user=self.mock_decode_token(
                    self.user_account_test_data.existing_admin.get("id")
                ),
                obj_data={
                    "old_password": "wrong!W12",
                    "new_password": "W@33f2335",
                },
            )
        assert invalid_password.value.status_code == 400
        assert "invalid" in invalid_password.value.error_message
